"""Collect three real resumed planning sessions and matched fresh-user-log controls."""
import argparse
import hashlib
import json
import sys
import tempfile
import time
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
import subprocess

STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[1]
sys.path.insert(0,str(ROOT))
from conversation_cli import turn
from text_trials import assess, save

STAGES = ["draft", "update-2", "update-3", "update-4", "update-5", "update-6", "final", "fresh-log"]


def h(data):
    return hashlib.sha256(data).hexdigest()


def request(case, i):
    if i < 6:
        return case["messages"][i]
    if i == 6:
        return case["final"]
    lines = [f"Message {n}: {m}" for n,m in enumerate(case["messages"],1)]
    return ("Below is the complete chronological record of the user's planning updates. "
            "Use it to answer the final request.\n\n" + "\n\n".join(lines) + "\n\n" + case["final"])


def replay(plan, dest):
    for name in plan["sequence"]:
        folder = dest / name
        r = json.loads((folder/"result.json").read_text(encoding="utf8"))
        assert list(r["turns"]) == STAGES
        for i,stage in enumerate(STAGES):
            case = plan["cases"][name]
            info = r["turns"][stage]
            parent = STAGES[i-1] if 0 < i < 7 else None
            assert info["parent_stage"] == parent
            assert info["prompt_sha256"] == h(request(case,i).encode())
            if info["status"] == "completed":
                raw = (folder/(stage+".txt")).read_bytes()
                assert info["response_sha256"] == h(raw)
                if i >= 6:
                    checks = assess(raw.decode(), case["expected"], "csv")
                    assert info["checks"] == checks
                    print(name,stage,checks)
            else:
                assert info["status"] in ("interrupted","not_started")


def collect(plan, dest):
    commit = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    cli = subprocess.check_output(["codex","--version"],text=True).strip()
    first = time.monotonic()
    with ExitStack() as stack:
        work, records, sessions = {}, {}, {}
        for name in plan["sequence"]:
            work[name] = stack.enter_context(tempfile.TemporaryDirectory(prefix="atlas-work-plan-"))
            (dest/name).mkdir(parents=True,exist_ok=False)
            records[name] = {"case":name,"model_requested":plan["model"],"effort":plan["effort"],
                             "protocol_commit":commit,"cli":cli,"started_utc":datetime.now(timezone.utc).isoformat(),
                             "turns":{}}
        for i,stage in enumerate(STAGES):
            if i < 7:
                time.sleep(max(0, first+i*plan["interval_minutes"]*60-time.monotonic()))
            for name in plan["sequence"]:
                record = records[name]
                case = plan["cases"][name]
                # The final control starts fresh in an empty new directory, even if the accumulated chat stopped.
                parent = STAGES[i-1] if 0 < i < 7 else None
                prompt = request(case,i)
                info = {"parent_stage":parent, "prompt_sha256":h(prompt.encode())}
                if parent and record["turns"][parent]["status"] != "completed":
                    info.update(status="not_started",reason="prior turn unavailable")
                else:
                    cwd = work[name] if i != 7 else stack.enter_context(tempfile.TemporaryDirectory(prefix="atlas-fresh-log-"))
                    info["started_utc"] = datetime.now(timezone.utc).isoformat()
                    got, session, msg = turn(cwd,prompt,plan,sessions.get(name) if parent else None)
                    info.update(got)
                    if got["other_item_types"]:
                        info["status"] = "interrupted"
                    if info["status"] == "completed" and msg is not None:
                        sessions[name] = session
                        raw = msg.encode("utf8")
                        (dest/name/(stage+".txt")).write_bytes(raw)
                        info["response_sha256"] = h(raw)
                        if i >= 6:
                            info["checks"] = assess(msg,case["expected"],"csv")
                record["turns"][stage] = info
                save(dest/name/"result.json",record)
                print(name,stage,info["status"],info.get("checks",""),flush=True)


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=["run","replay"])
    ap.add_argument("--output-dir",type=Path,default=STUDY/"runs/pilot")
    args=ap.parse_args()
    plan=json.loads((STUDY/"pilot.json").read_text(encoding="utf8"))
    if args.action=="run":
        collect(plan,args.output_dir)
    else:
        replay(plan,args.output_dir)
