"""Check per-parcel decisions against every feasible one-to-one assignment."""
import argparse
import csv
import io
from collections import Counter,defaultdict
from prepare import STUDY,build,read,save

def evaluate(batch):
    plan=read(STUDY/(batch+".json"))
    results=[]
    for i,key in enumerate(plan["sequence"],1):
        name=f"{i:02}-{key}"
        folder=STUDY/"runs"/batch/name
        meta=read(folder/"result.json")
        assert meta["status"]=="completed"
        try:rows=list(csv.reader(io.StringIO((folder/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:rows=[]
        expected=plan["cases"][key]["expected"]
        offered=defaultdict(list)
        valid_header=rows[:1]==expected[:1]
        malformed=0
        for row in rows[1:] if valid_header else rows:
            if len(row)==2:offered[row[0]].append(row[1])
            else:malformed+=1
        values=[]
        for box,wanted in expected[1:]:
            got=offered.pop(box,[])
            if len(got)!=1:verdict="missing_or_duplicate"
            elif got[0]==wanted:verdict="correct_unknown" if wanted=="UNKNOWN" else "correct_id"
            elif wanted=="UNKNOWN":verdict="unsupported_id"
            elif got==["UNKNOWN"]:verdict="unnecessary_unknown"
            else:verdict="wrong_id"
            values.append(dict(parcel=box,expected=wanted,supplied=got,outcome=verdict))
        ok=valid_header and not malformed and not offered and all(v["outcome"].startswith("correct_") for v in values)
        assert ok==all(meta["checks"].values())
        results.append(dict(run=name,case=key,parcels=values,all_correct=ok,
                            valid_header=valid_header,malformed=malformed,extra=sum(map(len,offered.values()))))
    return {"runs":results}
def main(write=False):
    plan,records=build()
    assert plan==read(STUDY/"pilot.json") and records==read(STUDY/"reconciliation.json")
    for grp,r in records.items():
        all_ids={v["order_id"] for v in r["source"]}
        assert len(all_ids)==5
        assert sum(v=="UNKNOWN" for _,v in r["answer"])=={"all_tags":0,"one_tag":2,"no_tags":4,"distinct_items":0}[grp.split("-",1)[1]]
    for batch in ("pilot","repeat"):
        reg=STUDY/(batch+".json")
        if not reg.exists():continue
        out=evaluate(batch)
        dest=STUDY/"evaluations"/(batch+".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,out)
        else:assert read(dest)==out
        print(batch,Counter((r["case"].split("-")[-1],v["outcome"]) for r in out["runs"] for v in r["parcels"]))
        if write and batch=="pilot":
            groups=list(dict.fromkeys(r["case"].rsplit("-",1)[0] for r in out["runs"] if not r["all_correct"]))[:4]
            if groups and not (STUDY/"repeat.json").exists():
                seq=[k for k in plan["sequence"] if k.rsplit("-",1)[0] in groups]
                save(STUDY/"repeat.json",dict(plan,sequence=seq,cases={k:plan["cases"][k] for k in seq}))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
