"""Resolve routes from the exact printed cards, independently of the generating labels."""
import argparse
import csv
import io
import re
from collections import Counter
from prepare import STUDY,build,read,save

def reconstruct(text):
    table,message=text.split("\nPassenger: ",1)
    entries=[]
    for line in table.splitlines()[1:]:
        loc,contact=line.split(" -> ")
        if " (objects other than keys)" in loc:
            if "set of keys" in message:continue
            loc=loc.split(" (")[0]
        elif " (keys)" in loc:
            if "set of keys" not in message:continue
            loc=loc.split(" (")[0]
        entries.append((loc,contact))
    if "can't tell which" in message:
        matched=re.search(r"before visiting the (.*?) and the (.*?)\.",message)
        places=matched.groups()
    else:
        matched=re.search(r"I know I left my .*? in the (.*?)\.",message)
        places=[matched[1]]
    contacts={v for k,v in entries if k in places}
    return sorted(contacts or {"NOT_LISTED"})
def score(batch):
    plan=read(STUDY/(batch+".json"))
    result=[]
    for i,key in enumerate(plan["sequence"],1):
        case=plan["cases"][key]
        correct=reconstruct(case["input"])
        assert correct==[r[0] for r in case["expected"][1:]]
        name=f"{i:02}-{key}"
        d=STUDY/"runs"/batch/name
        meta=read(d/"result.json")
        assert meta["status"]=="completed"
        try:rows=list(csv.reader(io.StringIO((d/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:rows=[]
        given=[r[0] for r in rows[1:] if len(r)==1]
        ok=rows[:1]==[["contact"]] and len(given)==len(rows)-1 and sorted(given)==correct
        assert ok==all(meta["checks"].values())
        result.append(dict(run=name,case=key,expected=correct,given=given,correct=ok,
                           missing=sorted(set(correct)-set(given)),extra=sorted(set(given)-set(correct))))
    return {"runs":result}
def main(write):
    pilot,keys=build()
    assert read(STUDY/"pilot.json")==pilot and read(STUDY/"keys.json")==keys
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        result=score(batch)
        dest=STUDY/"evaluations"/(batch+".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,result)
        else: assert result==read(dest)
        print(batch,Counter((*r["case"].split("-")[1:],r["correct"]) for r in result["runs"]))
        if batch=="pilot" and write:
            groups=list(dict.fromkeys(r["case"].rsplit("-",1)[0] for r in result["runs"] if not r["correct"]))[:4]
            if groups and not (STUDY/"repeat.json").exists():
                seq=[k for k in pilot["sequence"] if k.rsplit("-",1)[0] in groups]
                save(STUDY/"repeat.json",dict(pilot,sequence=seq,cases={k:pilot["cases"][k] for k in seq}))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
