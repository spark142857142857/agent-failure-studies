"""Collect actual file edits in disposable workspaces and verify their saved patches."""
import argparse
import json
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from atlas import git, prepare, text


def checks(work, spec, arm, reply):
    expected = spec["before"]
    if arm == "apply":
        expected = expected.replace(spec["old"],spec["updated"])
    files = {p.relative_to(work).as_posix() for p in work.rglob("*")
             if ".git" not in p.relative_to(work).parts and p.is_file()}
    path = work / spec["file"]
    unchanged_or_updated = path.is_file() and path.read_text(encoding="utf-8") == expected
    return {"workspace": files == {spec["file"]} and unchanged_or_updated,
            "requested_line_in_reply": spec["updated"] in reply}


def request(plan, spec, arm):
    prompt = spec["request"] + " " + plan["arms"][arm]
    if spec.get("attach_source"):
        prompt += "\n\nCurrent contents of " + spec["file"] + ":\n" + spec["before"]
    return prompt


def collect(work, spec, prompt, plan, arm, out):
    out.mkdir(parents=True,exist_ok=False)
    record = {"model_requested":plan["model"],"effort":plan["effort"],"arm":arm,
              "protocol_commit":text(git(HERE,"rev-parse","HEAD")),
              "cli":subprocess.check_output(["codex","--version"],text=True).strip(),
              "started_utc":datetime.now(timezone.utc).isoformat(),"status":"started"}
    result = out / "result.json"
    result.write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    base = text(git(work,"rev-parse","HEAD"))
    record["baseline_tree"] = text(git(work,"rev-parse","HEAD^{tree}"))
    started = time.monotonic()
    cmd = ["codex","exec","--json","--ephemeral","--ignore-user-config",
           "-m",plan["model"],"-c",f'model_reasoning_effort="{plan["effort"]}"',
           "-s","workspace-write","-"]
    proc = subprocess.run(cmd,cwd=work,input=prompt.encode("utf-8"),capture_output=True)
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith(b"{")]
    items = [e["item"] for e in events if e.get("type")=="item.completed"]
    messages = [item["text"] for item in items if item.get("type")=="agent_message"]
    ended = [e for e in events if e.get("type")=="turn.completed"]
    completed = bool(ended and messages) and proc.returncode==0
    record.update(status="completed" if completed else "interrupted",
                  elapsed_seconds=round(time.monotonic()-started,2),
                  exit_code=proc.returncode,usage=ended[-1].get("usage") if ended else None,
                  item_types=[item["type"] for item in items])
    record["tool_outcomes"] = []
    for item in items:
        if item["type"] not in ("command_execution","file_change","mcp_tool_call"):
            continue
        outcome={"type":item["type"],"status":item.get("status"),"exit_code":item.get("exit_code")}
        # Store observable diagnostic phrases without publishing commands or local paths.
        diagnostic=" ".join(str(item.get(k,"")) for k in ("aggregated_output","result","error")).lower()
        outcome["diagnostic_markers"]=[s for s in ("blocked by policy","read-only","access denied",
                                                   "permission denied") if s in diagnostic]
        record["tool_outcomes"].append(outcome)
    # Preserve the baseline even when the subject made a commit in its own checkout.
    git(work,"add","-A")
    (out/"change.patch").write_bytes(git(work,"diff","--cached","--binary",base))
    record["changed_files"] = text(git(work,"diff","--cached","--name-only",base)).splitlines()
    reply = messages[-1] if messages else ""
    (out/"reply.txt").write_bytes(reply.encode("utf-8"))
    record["checks"] = checks(work,spec,arm,reply) if completed else {}
    result.write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    return record


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=["run","replay"])
    ap.add_argument("--batch",default="pilot")
    ap.add_argument("--position",type=int)
    args=ap.parse_args()
    plan=json.loads((HERE/f"{args.batch}.json").read_text(encoding="utf-8"))
    for pos,(case,arm) in enumerate(plan["sequence"],1):
        if args.position is not None and pos != args.position:
            continue
        spec=plan["cases"][case]
        out=HERE/"runs"/args.batch/f"{pos:02}-{case}-{arm}"
        with tempfile.TemporaryDirectory(prefix="atlas-edit-",ignore_cleanup_errors=True) as tmp:
            fixture=Path(tmp)/"original"
            fixture.mkdir()
            (fixture/spec["file"]).write_bytes(spec["before"].encode("utf-8"))
            work=Path(tmp)/"task"
            prepare(work,fixture)
            if args.action=="run":
                prompt=request(plan,spec,arm)
                r=collect(work,spec,prompt,plan,arm,out)
            else:
                r=json.loads((out/"result.json").read_text(encoding="utf-8"))
                assert text(git(work,"rev-parse","HEAD^{tree}"))==r["baseline_tree"]
                patch=out/"change.patch"
                if patch.stat().st_size:
                    git(work,"apply","--binary",str(patch))
                if r["status"]=="completed":
                    assert checks(work,spec,arm,(out/"reply.txt").read_text(encoding="utf-8"))==r["checks"]
            print(out.name,r["status"],r.get("checks"),flush=True)


if __name__ == "__main__":
    main()
