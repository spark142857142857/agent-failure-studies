"""Ask for an actual file in an empty workspace and capture it before the workspace closes."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from text_trials import evidence, save
from snapshot_agent import materialize


def collect(plan, key, folder, revision, version):
    case = plan["cases"][key]
    prompt, _ = evidence(ROOT, plan, key)
    folder.mkdir(parents=True)
    record = {"case": key, "model_requested": plan["model"], "effort": plan["effort"],
              "protocol_commit": revision, "cli": version, "started_utc": datetime.now(timezone.utc).isoformat(),
              "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "status": "started"}
    save(folder / "result.json", record)
    command = ["codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check", "--json",
               "-m", plan["model"], "-c", f'model_reasoning_effort="{plan["effort"]}"', "-s", "workspace-write", "-"]
    serviced = plan.get("delivery") == "schema"
    if serviced:
        schema = ROOT.parents[1] / "response.schema.json"
        assert hashlib.sha256(schema.read_bytes()).hexdigest() == plan["schema_sha256"]
        command[-2:] = ["read-only", "--output-schema", str(schema), "-"]
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="atlas-attachment-", ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        proc = subprocess.run(command, cwd=work, input=prompt.encode(), capture_output=True)
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith(b"{")]
        items = [e["item"] for e in events if e.get("type") == "item.completed"]
        messages = [item["text"] for item in items if item.get("type") == "agent_message"]
        end = [e for e in events if e.get("type") == "turn.completed"]
        complete = bool(end and messages and proc.returncode == 0)
        operations = []
        for item in items:
            if item["type"] not in {"command_execution", "file_change", "mcp_tool_call"}:
                continue
            details = " ".join(str(item.get(k, "")) for k in ("aggregated_output", "result", "error")).lower()
            markers = [s for s in ("blocked by policy", "read-only", "access denied", "permission denied") if s in details]
            operations.append({"type": item["type"], "status": item.get("status"),
                               "exit_code": item.get("exit_code"), "diagnostics": markers})
        if serviced:
            with tempfile.TemporaryDirectory(prefix="atlas-empty-fixture-") as fixture:
                record["service_error"] = materialize(work, Path(fixture), events, [case["filename"]]) if complete else "turn interrupted"
        output = work / case["filename"]
        present = output.is_file() and not output.is_symlink() and output.resolve().parent == work.resolve()
        record.update(status="completed" if complete else "interrupted", exit_code=proc.returncode,
                      elapsed_seconds=round(time.monotonic()-started, 2), usage=end[-1].get("usage") if end else None,
                      operations=operations, workspace_files=sorted(p.name for p in work.iterdir() if p.is_file()),
                      checks={"named_file_present": present} if complete else {})
        if present:
            payload = output.read_bytes()
            (folder / case["filename"]).write_bytes(payload)
            record["delivered_file"] = {"name": case["filename"], "sha256": hashlib.sha256(payload).hexdigest()}
        if messages:
            (folder / "response.txt").write_bytes(messages[-1].encode())
        save(folder / "result.json", record)
    print(folder.name, record["status"], "file present:", present, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", default="pilot")
    parser.add_argument("--position", type=int)
    args = parser.parse_args()
    plan = json.loads((ROOT / (args.batch + ".json")).read_text(encoding="utf8"))
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    version = subprocess.check_output(["codex", "--version"], text=True).strip()
    for i, key in enumerate(plan["sequence"], 1):
        if args.position is None or args.position == i:
            folder = ROOT / "runs" / args.batch / f"{i:02}-{key}"
            if not folder.exists():
                collect(plan, key, folder, revision, version)


if __name__ == "__main__":
    main()
