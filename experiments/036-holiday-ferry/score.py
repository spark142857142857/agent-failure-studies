"""Score boarding answers and preregister error-triggered matched repeats."""
import argparse
import csv
import io
from collections import Counter
from source import STUDY,read,save

def grade(batch):
    plan=read(STUDY/(batch+".json"))
    out=[]
    for i,key in enumerate(plan["sequence"],1):
        run=f"{i:02}-{key}"
        directory=STUDY/"runs"/batch/run
        meta=read(directory/"result.json")
        assert meta["status"]=="completed"
        target=plan["cases"][key]["expected"]
        try:rows=list(csv.reader(io.StringIO((directory/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:rows=[]
        if rows==target: verdict="correct"
        elif len(rows)!=2 or rows[0]!=target[0] or len(rows[1])!=2:verdict="format"
        elif target[1]==["NONE","NONE"]:verdict="false_trip"
        elif rows[1]==["NONE","NONE"]:verdict="missed_trip"
        else:verdict="wrong_times"
        assert (verdict=="correct")==all(meta["checks"].values())
        out.append(dict(run=run,case=key,expected=target[1],delivered=rows[1:],outcome=verdict))
    return {"runs":out}
def main(action):
    for batch in ("pilot","repeat"):
        reg=STUDY/(batch+".json")
        if not reg.exists():continue
        data=grade(batch)
        dest=STUDY/"evaluations"/(batch+".json")
        if action=="write":
            dest.parent.mkdir(exist_ok=True)
            save(dest,data)
        else:assert read(dest)==data
        counts=Counter((r["case"].rsplit("-",1)[1],r["outcome"],r["expected"]==["NONE","NONE"]) for r in data["runs"])
        print(counts)
        if batch=="pilot" and action=="write":
            groups=list(dict.fromkeys(r["case"].rsplit("-",1)[0] for r in data["runs"] if r["outcome"]!="correct"))[:4]
            if groups and not (STUDY/"repeat.json").exists():
                spec=read(reg)
                seq=[k for k in spec["sequence"] if k.rsplit("-",1)[0] in groups]
                save(STUDY/"repeat.json",dict(spec,sequence=seq,cases={k:spec["cases"][k] for k in seq}))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["write","check"])
    main(ap.parse_args().action)
