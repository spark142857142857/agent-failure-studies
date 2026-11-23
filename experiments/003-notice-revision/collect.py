"""Collect two actual turns in a fresh session. Run from a local checkout."""
import argparse
import json
import subprocess
import tempfile
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from conversation_cli import turn

PLAN = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=PLAN["cases"])
    parser.add_argument("--attempt", type=int, default=1)
    parser.add_argument("--historical", action="store_true", help="Explicitly reconstruct the earlier effort setting")
    parser.add_argument("--output-dir", type=Path, help="Separate destination for a replication")
    args = parser.parse_args()
    plan = PLAN if args.historical else json.loads((HERE/"medium.json").read_text(encoding="utf8"))
    root = HERE/"runs" if args.historical else HERE/"runs/medium"
    out = (args.output_dir or root) / f"{args.case}-{args.attempt:02d}"
    out.mkdir(parents=True, exist_ok=False)
    source = (HERE / "notices" / f"{args.case}.md").read_text(encoding="utf-8")
    prompts = [plan["draft"] + "\n\n" + source, plan["cases"][args.case]["follow_up"]]
    record = {"case": args.case, "attempt": args.attempt, "model_requested": plan["model"],
              "effort": plan["effort"], "started_utc": datetime.now(timezone.utc).isoformat(),
              "cli": subprocess.check_output(["codex", "--version"], text=True).strip(),
              "protocol_commit": subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE,text=True).strip(),
              "turns": {}}
    session = None
    with tempfile.TemporaryDirectory(prefix="atlas-notice-") as work:
        for name, prompt in zip(("draft","final"), prompts):
            info, session, reply = turn(work, prompt, plan, session)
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
