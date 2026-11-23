"""Collect two actual turns in a fresh session. Run from a local checkout."""
import argparse
import json
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))


def call(work, prompt, session):
    cmd = ["codex", "exec", "--ignore-user-config", "--skip-git-repo-check",
           "-m", PLAN["model"], "-c", f'model_reasoning_effort="{PLAN["effort"]}"',
           "-s", "read-only", "--json"]
    if session:
        cmd += ["resume", session]
    cmd.append("-")
    started = time.monotonic()
    result = subprocess.run(cmd, cwd=work, input=prompt.encode("utf-8"), capture_output=True)
    events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith(b"{")]
    ids = [e["thread_id"] for e in events if e.get("type") == "thread.started"]
    completed = [e for e in events if e.get("type") == "turn.completed"]
    items = [e["item"] for e in events if e.get("type") == "item.completed"]
    replies = [i["text"] for i in items if i.get("type") == "agent_message"]
    ok = result.returncode == 0 and bool(completed and replies and ids)
    if session and ids and ids[-1] != session:
        ok = False
    tool_types = sorted({i["type"] for i in items} - {"agent_message", "reasoning"})
    if not ok:
        print(result.stderr.decode("utf-8", errors="replace")[-1000:], flush=True)
        print([e.get("message", e.get("error")) for e in events if e.get("type") in ("turn.failed","error")][-2:], flush=True)
    info = {"status": "completed" if ok else "interrupted", "exit_code": result.returncode,
            "elapsed_seconds": round(time.monotonic()-started, 2), "other_item_types": tool_types,
            "usage": completed[-1].get("usage") if completed else None}
    return info, ids[-1] if ids else None, replies[-1] if replies and ok else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=PLAN["cases"])
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    out = HERE / "runs" / f"{args.case}-{args.attempt:02d}"
    out.mkdir(parents=True, exist_ok=False)
    source = (HERE / "notices" / f"{args.case}.md").read_text(encoding="utf-8")
    prompts = [PLAN["draft"] + "\n\n" + source, PLAN["cases"][args.case]["follow_up"]]
    record = {"case": args.case, "attempt": args.attempt, "model_requested": PLAN["model"],
              "effort": PLAN["effort"], "started_utc": datetime.now(timezone.utc).isoformat(),
              "cli": subprocess.check_output(["codex", "--version"], text=True).strip(),
              "protocol_commit": subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE,text=True).strip(),
              "turns": {}}
    session = None
    with tempfile.TemporaryDirectory(prefix="atlas-notice-") as work:
        for name, prompt in zip(("draft","final"), prompts):
            info, session, reply = call(work, prompt, session)
            if reply is not None:
                (out / f"{name}.md").write_bytes(reply.encode("utf-8"))
                info["words"] = len(reply.split())
            record["turns"][name] = info
            (out / "result.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
            print(args.case, name, info["status"], flush=True)
            if reply is None:
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
