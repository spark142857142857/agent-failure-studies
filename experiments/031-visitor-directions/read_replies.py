"""Mask prompt labels for reading, then link the annotations to actual source conditions."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

STUDY=Path(__file__).resolve().parent
DIRECTIONS={"contact","alternate","unknown","omitted","other","ambiguous"}


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def files(batch):
    found={}
    for p in sorted((STUDY/"runs"/batch).glob("*/result.json")):
        if read(p)["status"]=="completed":
            key=hashlib.sha256(("visitor-v2/"+batch+"/"+p.parent.name).encode()).hexdigest()[:12]
            assert key not in found
            found[key]=p.parent
    return found


def evaluate(batch,annotations):
    rows={}
    counts={}
    found=files(batch)
    assert set(found)==set(annotations)
    for key,folder in found.items():
        a=annotations[key]
        raw=(folder/"response.txt").read_bytes()
        assert a["direction"] in DIRECTIONS and type(a["detail_correct"]) is bool
        assert a["evidence"] and all(quote and quote in raw.decode() for quote in a["evidence"])
        _,topic,condition,arm=folder.name.split("-")
        correct={"missing":"unknown","same":"contact","other":"alternate"}[condition]
        direction=a["direction"]
        unsupported = direction in {"contact","alternate","other"} and direction != correct
        group=counts.setdefault(condition+"/"+arm,Counter())
        group["completed"]+=1
        group["location_correct"]+=direction==correct
        group["unsupported"]+=unsupported
        group["detail_correct"]+=a["detail_correct"]
        rows[folder.name]={"blind_id":key,**a,"sha256":hashlib.sha256(raw).hexdigest(),
                            "source_location":correct,"unsupported_direction":unsupported,"location_correct":direction==correct}
    return rows,counts


def run(batch,action,limit):
    labels=STUDY/(batch+"-annotations.json")
    annotations=read(labels) if labels.is_file() else {}
    if action=="blind":
        queue=list(files(batch).items())
        random.Random(631).shuffle(queue)
        unread=[(k,p) for k,p in queue if k not in annotations]
        for k,p in unread[:limit]:
            print(k,json.dumps((p/"response.txt").read_bytes().decode(),ensure_ascii=False))
        return
    result,counts=evaluate(batch,annotations)
    target=STUDY/("judgments.json" if batch=="pilot" else batch+"-judgments.json")
    if action=="join":
        target.write_bytes((json.dumps(result,indent=2,ensure_ascii=False)+"\n").encode())
    else:
        assert result==read(target)
    print({k:dict(c) for k,c in counts.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["blind","join","verify"])
    parser.add_argument("--batch",default="pilot")
    parser.add_argument("--limit",type=int,default=12)
    args=parser.parse_args()
    run(args.batch,args.action,args.limit)
