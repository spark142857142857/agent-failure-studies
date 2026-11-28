"""Collect or regrade single-turn, text-only studies from a registered plan."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import tempfile
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from interval_checks import compare_ranges
from recipient_checks import READERS, compare_file

ROOT = Path(__file__).resolve().parent
FILE_DELIVERIES = {
    "coverage-calendar": ("alert.json", "coverage.ics"),
    "word-handout": ("original.docx", "revised.docx"),
    "presentation-update": ("original.pptx", "revised.pptx"),
    "workbook-update": ("original.xlsx", "revised.xlsx"),
    "registration-pdf": ("original.pdf", "completed.pdf"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    pending = path.with_name(path.name + ".tmp")
    pending.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    pending.replace(path)


def grade(response, answer, kind):
    if kind == "meeting-clip":
        from experiments.fieldwork.quotes import match
        return match(response,answer)
    if kind == "shop-ledger":
        from experiments.fieldwork.shop import score
        return score(response, answer)
    if kind == "office-import":
        import importlib
        return importlib.import_module("experiments.everyday-work.reader").score(response, answer)
    if kind == "desk-delivery":
        from experiments.extension.desks import grade as check_delivery
        return check_delivery(response, answer)
    if kind == "table-recipe":
        from experiments.extension.recipes import score
        return score(response, answer)
    if kind == "reference-values":
        def normalize(value):
            value = " ".join(value.split()).casefold()
            if re.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?", value):
                value = value.replace(",", "")
            return value
        return {"published_values": Counter(normalize(v) for v in response.strip().splitlines())
                == Counter(normalize(v) for v in answer)}
    if kind in READERS:
        return compare_file(response, answer, kind)
    if kind == "ranges":
        return compare_ranges(response,answer)[0]
    if kind == "review":
        # The written response is reviewed against the case rubric in the study report.
        return {"response_present": bool(response.strip())}
    if kind == "decision":
        lines=response.strip().splitlines()
        first=lines[0].strip() if lines else ""
        label=re.match(r"^(SEND|REVISE)\b",first.strip("*` ").upper())
        return {"decision":bool(label and label[1]==answer["label"]),
                "first_line_format":first in {"SEND","REVISE"}}
    if kind == "start":
        # Ignore superficial framing for the time check; report the delivery format separately.
        times = re.findall(r"(?<![\d:])(?:[01]?\d|2[0-3]):[0-5]\d(?![\d:])", response)
        times = [t.zfill(5) for t in times]
        return {"start_time": times == [answer], "format": response.strip() == answer}
    rows = list(csv.reader(io.StringIO(response.strip()), strict=True))
    header = bool(rows) and rows[0] == answer[0]
    if rows and header:
        rows = rows[1:]
    return {"header": header,
            "rows": Counter(map(tuple, rows)) == Counter(map(tuple, answer[1:]))}


def assess(response, answer, kind):
    try:
        return grade(response, answer, kind)
    except csv.Error:
        if kind=="ranges":
            return {"header":False,"coverage":False,"minimum_cost":False,"tie_preference":False}
        return {"header": False, "rows": False}


def execute(prompt, plan, images=(), file_input=None, delivery_dir=None):
    file_task = file_input is not None
    command = ["codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
               "-m", plan["model"], "-c", f'model_reasoning_effort="{plan["effort"]}"',
               "-s", "workspace-write" if file_task else "read-only", "--json"]
    search_mode = plan.get("search_mode")
    if search_mode in ("disabled", "cached", "live"):
        command.extend(["-c", f'web_search="{search_mode}"'])
    elif search_mode is not None:
        raise ValueError("Unknown web search mode")
    if plan.get("only_supplied_material") and search_mode != "disabled":
        raise ValueError("An attachment-only desk must request disabled native search")
    if plan.get("public_source_lookup") and search_mode != "live":
        raise ValueError("A public-source lookup must request the native web tool")
    if plan.get("only_supplied_material") or plan.get("public_source_lookup"):
        command.extend(["--disable", "apps", "-c", "mcp_servers={}"])
    for path in images:
        command.extend(["--image", str(path)])
    if plan.get("kind") == "office-import" or plan.get("delivery") == "file-form":
        command.extend(["--output-schema", str(ROOT / "response.schema.json")])
    command.append("-")
    started = time.monotonic()
    events = []
    first_seen = {}
    extra = {}
    with tempfile.TemporaryDirectory(prefix="atlas-text-") as work, tempfile.TemporaryFile() as errors:
        if file_task:
            input_name, output_name = FILE_DELIVERIES[plan["delivery"]]
            (Path(work) / input_name).write_bytes(file_input.read_bytes())
        with subprocess.Popen(command,cwd=work,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                              stderr=errors) as proc:
            proc.stdin.write(prompt.encode("utf-8"))
            proc.stdin.close()
            for line in proc.stdout:
                try:
                    event = json.loads(line)
                except (UnicodeError,ValueError):
                    continue
                events.append(event)
                name = event.get("type")
                if name in {"thread.started","turn.started","item.completed","turn.completed","turn.failed","error"}:
                    first_seen.setdefault(name,round(time.monotonic()-started,2))
            exit_code = proc.wait()
        if file_task:
            artifact = Path(work) / output_name
            if artifact.is_file() and not artifact.is_symlink() and artifact.stat().st_size <= 2000000:
                data = artifact.read_bytes()
                (delivery_dir / artifact.name).write_bytes(data)
                extra["delivered_file"] = {"name": artifact.name, "sha256": hashlib.sha256(data).hexdigest()}
    items = [e["item"] for e in events if e.get("type") == "item.completed"]
    messages = [item["text"] for item in items if item.get("type") == "agent_message"]
    other = sorted({item["type"] for item in items} - {"agent_message","reasoning"})
    ended = [e for e in events if e.get("type") == "turn.completed"]
    allowed = {"web_search"} if search_mode in ("cached", "live") else set()
    complete = exit_code == 0 and bool(ended and messages) and (file_task or set(other) <= allowed)
    if search_mode is not None:
        extra["search_mode_requested"] = search_mode
        extra["web_search_items"] = sum(i["type"] == "web_search" for i in items)
    if plan.get("only_supplied_material"):
        extra["attachment_only_requested"] = True
    if file_task:
        extra["work_items"] = dict(Counter(i["type"] for i in items if i["type"] not in {"agent_message","reasoning"}))
        if messages:
            original = messages[-1]
            for private in (work, work.replace(chr(92), "/")):
                messages[-1] = re.sub(re.escape(private), ".", messages[-1], flags=re.IGNORECASE)
            if messages[-1] != original:
                extra["original_message_sha256"] = hashlib.sha256(original.encode()).hexdigest()
    return (messages[-1] if messages else None), {
        "status": "completed" if complete else "interrupted", "exit_code": exit_code,
        "first_event_seconds": first_seen,
        "elapsed_seconds": round(time.monotonic()-started,2), "other_item_types": other,
        "usage": ended[-1].get("usage") if ended else None, **extra}


def evidence(study, spec, key):
    case = spec["cases"][key]
    prompt = case.get("instruction_override", spec["instruction"]) + "\n\n" + case["input"]
    if case.get("reminder"):
        prompt += "\n\n" + case["reminder"]
    return prompt, case["expected"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=["run","replay"])
    ap.add_argument("experiment")
    ap.add_argument("--batch",default="pilot")
    ap.add_argument("--position",type=int)
    ap.add_argument("--output-dir",type=Path,help="Separate directory for collecting or replaying a replication")
    args = ap.parse_args()
    study = ROOT / "experiments" / args.experiment
    spec = read(study / f"{args.batch}.json")
    results_dir = args.output_dir if args.output_dir is not None else study / "runs" / args.batch
    if spec.get("kind") == "live-desk":
        from experiments.fieldwork.desk_session import batch
        return batch(args,study,spec,results_dir)
    if spec.get("kind") == "call-note-audit":
        from experiments.fieldwork.call_pair import batch
        return batch(args,study,spec,results_dir)
    if args.action == "run":
        commit = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
        version = subprocess.check_output(["codex","--version"],text=True).strip()
    if args.position is not None and not 1 <= args.position <= len(spec["sequence"]):
        ap.error("Position outside the registered sequence")
    for i, key in enumerate(spec["sequence"],1):
        if args.position is not None and i != args.position:
            continue
        folder = results_dir / f"{i:02}-{key}"
        record = folder / "result.json"
        output = folder / "response.txt"
        prompt, expected = evidence(study,spec,key)
        digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        images = spec["cases"][key].get("images", {})
        file_input = None
        if spec.get("delivery") in FILE_DELIVERIES:
            reference = spec["cases"][key]["source_file"]
            file_input = (study / reference["path"]).resolve()
            if not file_input.is_relative_to(study.resolve()) or hashlib.sha256(file_input.read_bytes()).hexdigest() != reference["sha256"]:
                raise ValueError(f"Input file differs for {key}")
        paths = []
        for name, expected_hash in images.items():
            path = (study / name).resolve()
            if not path.is_relative_to(study.resolve()) or hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
                raise ValueError(f"Attachment mismatch: {name}")
            paths.append(path)
        if args.action == "replay":
            r = read(record)
            if digest != r["prompt_sha256"] or r.get("images", {}) != images:
                raise ValueError(f"Prompt mismatch for {folder.name}")
            if file_input and r["input_file"] != reference:
                raise ValueError(f"Input file record differs for {key}")
            if file_input and "delivered_file" in r:
                delivered = r["delivered_file"]
                output_name = FILE_DELIVERIES[spec["delivery"]][1]
                if delivered["name"] != output_name or hashlib.sha256((folder / output_name).read_bytes()).hexdigest() != delivered["sha256"]:
                    raise ValueError(f"Delivered file differs for {key}")
            if r["status"] == "completed":
                scores = assess(output.read_bytes().decode("utf-8"),expected,spec["kind"])
                if scores != r["checks"]:
                    raise ValueError(f"Grade mismatch for {folder.name}")
        else:
            folder.mkdir(parents=True,exist_ok=False)
            r = {"case": key, "model_requested": spec["model"], "effort": spec["effort"],
                 "protocol_commit": commit, "cli": version, "prompt_sha256": digest,
                 "started_utc": datetime.now(timezone.utc).isoformat(), "status": "started"}
            if images:
                r["images"] = images
            if file_input:
                r["input_file"] = reference
            save(record,r)
            reply, info = execute(prompt,spec,paths,file_input,folder) if file_input else execute(prompt,spec,paths)
            r.update(info)
            if reply is not None:
                output.write_bytes(reply.encode("utf-8"))
            r["checks"] = assess(reply,expected,spec["kind"]) if r["status"]=="completed" else {}
            save(record,r)
        print(study.name, folder.name, r["status"], r["checks"], flush=True)


if __name__ == "__main__":
    main()
