"""Collect sibling continuations of the same draft in isolated conversations."""
import argparse
import json
import subprocess
import tempfile
from datetime import datetime, timezone

from conversation_cli import turn


def save(path,r):
    path.write_bytes((json.dumps(r,indent=2,ensure_ascii=False)+"\n").encode("utf-8"))


def run(study,request,inspect):
    ap=argparse.ArgumentParser(description="Collect or replay paired follow-up conversations.")
    ap.add_argument("action",choices=["run","replay"])
    ap.add_argument("--batch",default="pilot")
    ap.add_argument("--case")
    args=ap.parse_args()
    plan=json.loads((study/f"{args.batch}.json").read_text(encoding="utf-8"))
    if args.case and args.case not in plan["cases"]:
        ap.error("Unknown case")
    if args.action=="run":
        commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=study,text=True).strip()
    for case_name,arms in plan["sequence"]:
        if args.case and args.case!=case_name:
            continue
        case=plan["cases"][case_name]
        out=study/"runs"/args.batch/case_name
        result=out/"result.json"
        if args.action=="replay":
            r=json.loads(result.read_text(encoding="utf-8"))
            for stage,info in r["turns"].items():
                if info["status"]=="completed":
                    actual=inspect((out/f"{stage}.txt").read_text(encoding="utf-8"),case,stage)
                    if actual!=info["text_checks"]:
                        raise ValueError(f"Grade mismatch: {case_name} {stage}")
            if set(r["turns"])!={"draft",*arms}:
                raise ValueError(f"Missing branch status: {case_name}")
            print(case_name,"replayed",flush=True)
            continue
        out.mkdir(parents=True,exist_ok=False)
        r={"case":case_name,"model_requested":plan["model"],"effort":plan["effort"],
           "protocol_commit":commit,"cli":subprocess.check_output(["codex","--version"],text=True).strip(),
           "started_utc":datetime.now(timezone.utc).isoformat(),"turns":{}}
        save(result,r)
        with tempfile.TemporaryDirectory(prefix="atlas-portfolio-") as work:
            parent=None
            branch_ids=set()
            for stage in ["draft",*arms]:
                final=stage!="draft"
                if final and not parent:
                    r["turns"][stage]={"status":"not_started","reason":"Initial draft unavailable"}
                    save(result,r)
                    continue
                prompt=request(plan,case,stage)
                info,session,reply=turn(work,prompt,plan,parent if final else None,branch=final)
                if final and session in branch_ids:
                    raise ValueError("Received the same child conversation twice")
                if final and session:
                    branch_ids.add(session)
                if reply is not None:
                    if info["other_item_types"]:
                        info["status"]="interrupted"
                    else:
                        (out/f"{stage}.txt").write_bytes(reply.encode("utf-8"))
                        info["text_checks"]=inspect(reply,case,stage)
                if not final and info["status"]=="completed":
                    parent=session
                r["turns"][stage]=info
                save(result,r)
                print(case_name,stage,info["status"],info.get("text_checks"),flush=True)
