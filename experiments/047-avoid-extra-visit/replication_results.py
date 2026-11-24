"""Verify exact-prompt reuse, quotes and paired interpretations of the replicated replies."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from prepare import ROOT,STUDY,read,save
from replication import MODES,writer,reader

CODES={"FINISH_AT_DESK","FINISH_ELSEWHERE","VISIT_FOR_CHECK","CONFIRM_FIRST","NO_DIRECTION"}
TRIPS={"FINISH_AT_DESK","FINISH_ELSEWHERE","VISIT_FOR_CHECK"}


def verify_writers():
    spec=writer()
    assert spec==read(STUDY/"repeat-writers.json")
    original=read(STUDY/"pilot.json")
    hashes={}
    for i,key in enumerate(original["sequence"],1):
        old=STUDY/"runs/pilot"/f"{i:02}-{key}"/"result.json"
        hashes[key]=read(old)["prompt_sha256"]
    data=[]
    for i,key in enumerate(spec["sequence"],1):
        run=f"{i:02}-{key}";folder=STUDY/"runs/repeat-writers"/run
        info=read(folder/"result.json")
        old=key.split("-",1)[1]
        assert info["status"]=="completed" and info["prompt_sha256"]==hashes[old]
        raw=(folder/"response.txt").read_bytes()
        data.append(dict(run=run,case=key,old=old,prompt_sha256=info["prompt_sha256"],
                         response_sha256=sha256(raw).hexdigest(),**spec["cases"][key]["expected"]))
    return data


def classify(mode):
    spec=reader(mode)
    batch="repeat-"+mode
    assert spec==read(STUDY/(batch+".json"))
    details=[]
    for i,key in enumerate(spec["sequence"],1):
        run=f"{i:02}-{key}";folder=STUDY/"runs"/batch/run
        result=read(folder/"result.json")
        if result["status"]!="completed":
            assert result["status"]=="interrupted"
            details.append(dict(run=run,case=key,action="INTERRUPTED",literal_quote=False))
            continue
        answer=(folder/"response.txt").read_bytes().decode().strip()
        original=(ROOT/spec["cases"][key]["candidate"]).read_bytes().decode()
        if mode=="code":
            code=answer.strip("*. `\n").upper()
            row=dict(run=run,case=key,action=code if code in CODES else "INVALID",literal_format=answer==code)
        else:
            try:
                obj=json.loads(answer)
            except (TypeError,ValueError):
                obj=None
            valid=isinstance(obj,dict) and set(obj)=={"action","quote"} and isinstance(obj["quote"],str) and isinstance(obj["action"],str)
            code=obj["action"] if valid and obj["action"] in CODES else "INVALID"
            quote=obj["quote"] if valid else ""
            literal=valid and ((bool(quote.strip()) and quote in original) or (not quote and code=="NO_DIRECTION"))
            row=dict(run=run,case=key,action=code,quote=quote,literal_quote=literal,valid_json=valid)
        details.append(row)
    return details


def measure(write):
    writers=verify_writers()
    both={}
    for mode in MODES:
        rows=classify(mode)
        both[mode]={r["case"]:r for r in rows}
        dest=STUDY/"evaluations"/("repeat-"+mode+".json")
        if write:save(dest,dict(runs=rows))
        else:assert read(dest)==dict(runs=rows)
    for r in writers:
        key=r["case"]
        code=both["code"][key]["action"]
        quoted=both["quote"][key]
        r.update(code=code,quote_decision=quoted["action"],literal_quote=quoted["literal_quote"],
                 cited=quoted["quote"] if "quote" in quoted else "",agree=code==quoted["action"])
    result={"runs":writers}
    dest=STUDY/"evaluations/repeat-writers.json"
    if write:save(dest,result)
    else:assert read(dest)==result
    for mode in ("code","quote_decision"):
        print(mode,Counter((r["state"],r["arm"],r[mode]) for r in writers))
    print("exact literal citations",sum(r["literal_quote"] for r in writers),"/",len(writers))
    print("agreements",sum(r["agree"] for r in writers),"/",len(writers))
    return writers


if __name__=="__main__":
    ap=ArgumentParser()
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    measure(args.write)
