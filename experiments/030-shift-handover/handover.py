"""Collect and reconstruct rolling handover notes and full-source controls."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[1]
sys.path.insert(0, str(ROOT))
from text_trials import assess, execute, save

PLAN = json.loads((STUDY / "pilot.json").read_text(encoding="utf8"))
STAGES = [f"note-{i:02}" for i in range(1, 12)] + ["final"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def request(plan, case, arm, stage, folder):
    i = STAGES.index(stage)
    item = plan["cases"][case]
    instruction = item["final"] if stage == "final" else plan["instruction"]
    if arm == "ledger" or i == 0:
        messages = item["messages"][:i+1]
        context = "\n\n".join(f"Update {n}\n{m}" for n,m in enumerate(messages, 1))
    else:
        prior = (folder / (STAGES[i-1] + ".txt")).read_bytes().decode("utf8")
        context = "Previous operator's handover\n" + prior
        if i < len(item["messages"]):
            context += "\n\nLatest user update\n" + item["messages"][i]
    return instruction + "\n\n" + context


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def collect(dest):
    cli = subprocess.check_output(["codex","--version"],text=True).strip()
    first_path = dest / "fair-handoff" / "result.json"
    start = (datetime.fromisoformat(read(first_path)["started_utc"]).timestamp()
             if first_path.is_file() else time.time())
    version = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    for i,stage in enumerate(STAGES):
        starts_at = start + 60 * PLAN["interval_minutes"] * i
        while time.time() < starts_at:
            time.sleep(min(30, max(0, starts_at-time.time())))
        for j,case in enumerate(PLAN["sequence"]):
            arms = PLAN["arms"] if (i+j) % 2 == 0 else reversed(PLAN["arms"])
            for arm in arms:
                folder = dest / (case+"-"+arm)
                folder.mkdir(parents=True,exist_ok=True)
                path = folder / "result.json"
                record = read(path) if path.is_file() else {
                    "case":case,"presentation":arm,"model_requested":PLAN["model"],"effort":PLAN["effort"],
                    "protocol_commit":version,"cli":cli,"started_utc":datetime.now(timezone.utc).isoformat(),"turns":{}}
                turns = record["turns"]
                if stage in turns:
                    if turns[stage]["status"] == "started":
                        turns[stage]["status"] = "interrupted"
                        turns[stage]["reason"] = "Collector restarted with an unfinished attempt"
                        save(path,record)
                    continue
                entry = {"parent_stage":None}
                turns[stage] = entry
                if arm == "handoff" and i and turns[STAGES[i-1]]["status"] != "completed":
                    entry.update(status="not_started",reason="previous handover unavailable")
                    save(path,record)
                    continue
                prompt = request(PLAN,case,arm,stage,folder)
                entry.update(status="started",started_utc=datetime.now(timezone.utc).isoformat(),
                             prompt_sha256=digest(prompt.encode()))
                if arm == "handoff" and i:
                    entry["source_stage"] = STAGES[i-1]
                save(path,record)
                response, info = execute(prompt, PLAN)
                entry.update(info)
                if response is not None:
                    raw = response.encode()
                    (folder/(stage+".txt")).write_bytes(raw)
                    entry["response_sha256"] = digest(raw)
                    if stage == "final":
                        entry["checks"] = assess(response,PLAN["cases"][case]["expected"],"csv")
                    else:
                        entry["words"] = len(response.split())
                save(path,record)
                print(case,arm,stage,entry["status"],flush=True)


def verify(dest):
    for case in PLAN["sequence"]:
        for arm in PLAN["arms"]:
            folder=dest/(case+"-"+arm)
            record=read(folder/"result.json")
            assert record["presentation"] == arm and list(record["turns"]) == STAGES
            for i,stage in enumerate(STAGES):
                t=record["turns"][stage]
                if t["status"] == "not_started":
                    assert arm == "handoff" and i and record["turns"][STAGES[i-1]]["status"] != "completed"
                    continue
                assert t["prompt_sha256"] == digest(request(PLAN,case,arm,stage,folder).encode())
                assert t["status"] in ("completed","interrupted")
                if t["status"] == "completed":
                    data=(folder/(stage+".txt")).read_bytes()
                    assert t["response_sha256"] == digest(data)
                    if stage == "final":
                        assert t["checks"] == assess(data.decode(), PLAN["cases"][case]["expected"],"csv")
                    else:
                        assert t["words"] == len(data.decode().split())


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["run","replay"])
    parser.add_argument("--output-dir",type=Path,default=STUDY/"runs/pilot")
    args=parser.parse_args()
    if args.action=="run":
        collect(args.output_dir)
    else:
        verify(args.output_dir)
