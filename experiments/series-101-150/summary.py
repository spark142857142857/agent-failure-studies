"""Count observed turns once, using the native recipient for executable query batches."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
TARGET=ROOT/"reports/round-101-150.json"
ROUND_BATCHES = {
    "covered", "pilot", "printed", "programs", "public-counts", "query-repeat", "repeat",
    "retry-pilot", "retry-ties", "retry-transfer", "source-copy", "source-copy-explicit",
    "ties", "token-repeat", "transfer", "unicode", "unicode-explicit",
}


def merge(out,key,values):
    counts=out.setdefault(key,Counter())
    counts.update(values)


def tally():
    combined=Counter()
    batches={};studies={}
    for study in sorted((ROOT/"experiments").iterdir()):
        number = study.name.split("-", 1)[0]
        if not number.isdigit() or not 101<=int(number)<=150:continue
        for plan_dir in sorted((study/"runs").iterdir()):
            batch=plan_dir.name
            # Preserve the published round's denominator when a case gains new follow-ups.
            if batch not in ROUND_BATCHES:continue
            plan=json.loads((study/(batch+".json")).read_bytes())
            native={}
            if batch in ("programs","query-repeat"):
                source=json.loads((study/"evaluations"/(batch+".json")).read_bytes())
                native={r["run"]:all(r["direct"]) for r in source["runs"]}
            for i,case in enumerate(plan["sequence"],1):
                name=f"{i:02}-{case}"
                rec=json.loads((plan_dir/name/"result.json").read_bytes())
                assert rec["case"]==case and rec["status"] in ("completed","interrupted")
                values={"turns":1,"completed":0,"passed":0,"missed":0,"interrupted":0}
                if rec["status"]=="completed":
                    ok=native[name] if batch in ("programs","query-repeat") else all(rec["checks"].values())
                    values.update(completed=1,passed=int(ok),missed=int(not ok))
                else:values['interrupted']=1
                combined.update(values);merge(batches,batch,values);merge(studies,study.name,values)
    return {"totals":dict(combined),"by_batch":{k:dict(v) for k,v in sorted(batches.items())},
            "by_study":{k:dict(v) for k,v in sorted(studies.items())}}


if __name__=="__main__":
    data=tally()
    if "--write" in sys.argv:TARGET.write_bytes((json.dumps(data,indent=2)+"\n").encode())
    else:assert data==json.loads(TARGET.read_bytes())
    print(data["totals"])
