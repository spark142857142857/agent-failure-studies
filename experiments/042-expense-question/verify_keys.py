"""Check both ledgers, distinguish ordinary misses from substituting the other question."""
import argparse
import csv
import io
from collections import Counter
from prepare import STUDY,build,read,save

def grade(batch):
    spec=read(STUDY/(batch+".json"))
    pilot=read(STUDY/"pilot.json")
    results=[]
    for i,key in enumerate(spec["sequence"],1):
        name=f"{i:02}-{key}"
        d=STUDY/"runs"/batch/name
        meta=read(d/"result.json")
        assert meta["status"]=="completed"
        try:rows=list(csv.reader(io.StringIO((d/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:rows=[]
        receipt,rule,mode=key.split("-")
        other="net" if rule=="printed" else "printed"
        expected=spec["cases"][key]["expected"]
        alternative=pilot["cases"]["-".join([receipt,other,mode])]["expected"]
        correct=rows==expected
        assert correct==all(meta["checks"].values())
        results.append(dict(run=name,case=key,expected=expected[1][0],delivered=rows[1:],
                            correct=correct,rule_matters=expected!=alternative,followed_other_rule=not correct and rows==alternative))
    return {"runs":results}
def main(write):
    pilot=build()
    assert read(STUDY/"pilot.json")==pilot
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        data=grade(batch)
        print(batch,Counter((*r["case"].split("-")[1:],r["correct"]) for r in data["runs"]))
        dest=STUDY/"evaluations"/(batch+".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,data)
        else:assert data==read(dest)
        if write and batch=="pilot":
            chosen=list(dict.fromkeys(r["case"].split("-")[0] for r in data["runs"] if r["followed_other_rule"]))[:3]
            if chosen and not (STUDY/"repeat.json").exists():
                seq=[k for k in pilot["sequence"] if k.split("-")[0] in chosen]
                save(STUDY/"repeat.json",dict(pilot,cases={k:pilot["cases"][k] for k in seq},sequence=seq))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
