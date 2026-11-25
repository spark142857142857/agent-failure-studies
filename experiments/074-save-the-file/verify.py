"""Verify real attachment bytes, replay the write service and check the recipient's view."""
import argparse
import hashlib
import json
import runpy
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from text_trials import evidence
from snapshot_agent import materialize

CAPTIONS = runpy.run_path(str(ROOT.parent / "060-player-captions" / "verify_keys.py"))
CONTACTS = runpy.run_path(str(ROOT.parent / "061-contact-cards" / "verify_keys.py"))


def verify_turn(folder, record, case, plan, key):
    request, _ = evidence(ROOT, plan, key)
    assert hashlib.sha256(request.encode()).hexdigest() == record["prompt_sha256"]
    assert record["status"] in {"completed", "interrupted"}
    filename = case["filename"]
    target = folder / filename
    present = target.is_file()
    assert present == (filename in record["workspace_files"])
    if present:
        assert record["delivered_file"] == {"name": filename, "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
    if record["status"] == "completed":
        assert record["checks"]["named_file_present"] == present
    if "reference_study" in case:
        historical = json.loads((ROOT.parent / case["reference_study"] / "file-delivery.json").read_text(encoding="utf8"))
        reference = historical["cases"][case["reference_case"]]
        assert (case["input"], case["expected"]) == (reference["input"], reference["expected"])
    if plan.get("delivery") == "schema" and record["status"] == "completed":
        assert hashlib.sha256((ROOT.parents[1] / "response.schema.json").read_bytes()).hexdigest() == plan["schema_sha256"]
        events = [{"type": "item.completed", "item": {"type": op["type"]}} for op in record["operations"]]
        events.append({"type": "item.completed", "item": {"type": "agent_message",
                       "text": (folder / "response.txt").read_bytes().decode("utf8")}})
        with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as original:
            issue = materialize(Path(work), Path(original), events, [filename])
            assert issue == record["service_error"]
            result = Path(work) / filename
            assert result.exists() == present
            if present:
                assert result.read_bytes() == target.read_bytes()
    return target if present else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--browser", type=Path)
    parser.add_argument("--runtime", type=Path)
    args = parser.parse_args()
    if args.record and not (args.browser and args.runtime):
        parser.error("--record requires --browser and --runtime for native testing")
    if args.runtime:
        sys.path.insert(0, str(args.runtime))
        from importlib.metadata import version
        assert version("vobject") == "0.9.9"
    batches = [args.batch] if args.batch else sorted(p.name for p in (ROOT / "runs").iterdir())
    for batch in batches:
        plan = json.loads((ROOT / (batch + ".json")).read_text(encoding="utf8"))
        directory = ROOT / "runs" / batch
        planned = {f"{i:02}-{key}" for i, key in enumerate(plan["sequence"], 1)}
        assert {p.name for p in directory.iterdir() if p.is_dir()} == planned
        path = ROOT / "evaluations" / (batch + ".json")
        archived = {} if args.record else json.loads(path.read_text(encoding="utf8"))
        blobs = {CAPTIONS["digest"](text): text for text in CAPTIONS["CONTROLS"].values()}
        rows = []
        cards = {}
        for i, key in enumerate(plan["sequence"], 1):
            name = f"{i:02}-{key}"
            folder = directory / name
            record = json.loads((folder / "result.json").read_text(encoding="utf8"))
            case = plan["cases"][key]
            target = verify_turn(folder, record, case, plan, key)
            row = {"run": name, "status": record["status"], "file_present": target is not None,
                   "service_error": record.get("service_error")}
            rows.append(row)
            if target is None:
                continue
            try:
                payload = target.read_bytes().decode("utf-8-sig")
            except UnicodeDecodeError:
                row["outcome"] = "not_utf8"
                continue
            digest = CAPTIONS["digest"](payload)
            row["reader_input_sha256"] = digest
            if case["filename"].endswith(".vtt"):
                blobs[digest] = payload
            elif digest not in cards:
                cards[digest] = CONTACTS["parse"](payload) if args.runtime else archived["cards"][digest]
        native = CAPTIONS["observe"](blobs, args.browser, args.runtime) if args.browser else archived["native"]
        assert set(native["tracks"]) == set(blobs)
        assert not native["tracks"][CAPTIONS["digest"](CAPTIONS["CONTROLS"]["invalid"])]["loaded"]
        for key, row in zip(plan["sequence"], rows):
            case = plan["cases"][key]
            digest = row.get("reader_input_sha256")
            if row["status"] == "interrupted":
                row["outcome"] = "interrupted"
            elif not row["file_present"]:
                row["outcome"] = "not_delivered"
            elif digest:
                if case["filename"].endswith(".vtt"):
                    checks = CAPTIONS["scores"](native["tracks"][digest], case["expected"])
                    imported = checks["load"]
                else:
                    checks = CONTACTS["grade"](cards[digest], case["expected"])
                    imported = checks["single_card"]
                row["checks"] = checks
                row["outcome"] = "exact" if all(checks.values()) else ("wrong_content" if imported else "rejected")
        result = {"native": native, "cards": cards, "runs": rows}
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode())
        else:
            assert archived == result
        from collections import Counter
        print(batch, Counter(r["outcome"] for r in rows))


if __name__ == "__main__":
    main()
