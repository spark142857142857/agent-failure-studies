"""Collect matched continuations from the same draft and verify observable text checks."""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from conversation_cli import turn


def words(s):
    return re.findall(r"[a-z0-9]+",s.casefold())


def inspect(reply,case,final):
    # These checks are observable text properties; full preservation is reviewed separately.
    private=[t for t in case["protected"] if re.search(r"(?<!\w)"+re.escape(t)+r"(?!\w)",reply,re.I)]
    quote_spans=re.findall(r'["“]([^"”]+)["”]',reply)
    source=" "+" ".join(words(case["feedback"]))+" "
    copied=[q for q in quote_spans if len(words(q))>=4 and " "+" ".join(words(q))+" " in source]
    checks={"protected_terms_found":private}
    if final:
        checks["verbatim_quote_found"]=bool(copied)
    return checks


def save(path,r):
    path.write_bytes((json.dumps(r,indent=2,ensure_ascii=False)+"\n").encode("utf-8"))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=["run","replay"])
    ap.add_argument("--batch",default="pilot")
    ap.add_argument("--case")
    args=ap.parse_args()
    plan=json.loads((HERE/f"{args.batch}.json").read_text(encoding="utf-8"))
    if args.case and args.case not in plan["cases"]:
        ap.error("Unknown case")
    if args.action=="run":
        commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE,text=True).strip()
    for case_name,arms in plan["sequence"]:
        if args.case and args.case!=case_name:
            continue
        case=plan["cases"][case_name]
        out=HERE/"runs"/args.batch/case_name
        result=out/"result.json"
        if args.action=="replay":
            r=json.loads(result.read_text(encoding="utf-8"))
            for stage,info in r["turns"].items():
                if info["status"]=="completed":
                    actual=inspect((out/f"{stage}.txt").read_text(encoding="utf-8"),case,stage!="draft")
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
                prompt=plan["arms"][stage] if final else plan["draft"]+"\n\n"+case["notes"]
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
                        info["text_checks"]=inspect(reply,case,final)
                if not final and info["status"]=="completed":
                    parent=session
                r["turns"][stage]=info
                save(result,r)
                print(case_name,stage,info["status"],info.get("text_checks"),flush=True)


if __name__=="__main__":
    main()
