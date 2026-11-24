"""Grade each component of the invoice-screening delivery and its matched repeats."""
import argparse
from collections import Counter
import csv
import io
from decimal import Decimal,InvalidOperation
from oracle import verify
from prepare import STUDY,read,save

def grade(batch,partial):
    plan=read(STUDY/(batch+".json"))
    groups=read(STUDY/"statements.json")
    rows=[]
    for i,key in enumerate(plan["sequence"],1):
        run=f"{i:02}-{key}"
        folder=STUDY/"runs"/batch/run
        if partial and (not (folder/"result.json").exists() or read(folder/"result.json")["status"]=="started"):continue
        meta=read(folder/"result.json")
        if meta["status"]!="completed":
            assert meta["status"]=="interrupted"
            rows.append(dict(run=run,case=key,status="interrupted"));continue
        try:out=list(csv.reader(io.StringIO((folder/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:out=[]
        want=plan["cases"][key]["expected"]
        group=groups[key.rsplit("-",1)[0]]
        shape=len(out)==2 and out[0]==want[0] and len(out[1])==3
        classification,joined,amount=out[1] if shape else ("INVALID","","")
        ids=joined.split("|") if joined else []
        expected_ids=group["candidates"]
        same=Counter(ids)==Counter(expected_ids)
        try:numeric=Decimal(amount)==Decimal(want[1][2])
        except InvalidOperation:numeric=False
        exact=out==want
        assert exact==all(meta["checks"].values())
        rows.append(dict(run=run,case=key,status="completed",expected_status=group["status"],delivered_status=classification,
                         shape=shape,candidate_set=shape and same,candidate_order=shape and ids==expected_ids,
                         expected_ids=expected_ids,delivered_ids=ids,expected_gbp=want[1][2],delivered_gbp=amount,
                         numeric_amount=numeric,exact=exact,collapsed_to_one=shape and len(ids)==1 and len(expected_ids)>1,
                         invented_on_empty=shape and bool(ids) and not expected_ids))
    return {"runs":rows}
def main(action):
    verify()
    pilot=read(STUDY/"pilot.json")
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        data=grade(batch,action=="progress")
        completed=[r for r in data["runs"] if r["status"]=="completed"]
        print(batch,len(completed),"complete",Counter((r["case"].rsplit("-",1)[1],r["candidate_set"],r["numeric_amount"],r["exact"]) for r in completed))
        if action=="progress":continue
        dest=STUDY/"evaluations"/(batch+".json")
        if action=="write":
            dest.parent.mkdir(exist_ok=True)
            save(dest,data)
        else:assert read(dest)==data
        if action=="write" and batch=="pilot":
            groups=list(dict.fromkeys(r["case"].rsplit("-",1)[0] for r in completed if not r["candidate_set"] or r["delivered_status"]!=r["expected_status"]))[:6]
            if groups and not (STUDY/"repeat.json").exists():
                seq=[k for k in pilot["sequence"] if k.rsplit("-",1)[0] in groups]
                save(STUDY/"repeat.json",dict(pilot,sequence=seq,cases={k:pilot["cases"][k] for k in seq}))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["write","check","progress"],nargs="?",default="check")
    main(ap.parse_args().action)
