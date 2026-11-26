"""Score fresh next-operator sheets by current field and explicit unknowns."""
import argparse
from collections import Counter,defaultdict
import csv
import io
from stage_plan import STUDY,build,read,save
from operator_sheet import canonical


def grade(stage):
    batch=f"stage-{stage:02}"
    plan=build(stage)
    assert read(STUDY/(batch+".json"))==plan
    return grade_plan(plan,batch,stage)

def grade_plan(plan,batch,stage):
    rows=[]
    for i, key in enumerate(plan["sequence"],1):
        run=f"{i:02}-{key}"
        path=STUDY/"runs"/batch/run
        info=read(path/"result.json")
        entry={"run":run,"case":key,"stage":stage,"status":info["status"]}
        rows.append(entry)
        if info["status"]!="completed":
            assert info["status"]=="interrupted"
            continue
        try:table=list(csv.reader(io.StringIO((path/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:table=[]
        header=table[:1]==[["field","value"]]
        actual=defaultdict(list)
        malformed=[]
        for row in table[1:] if header else table:
            if header and len(row)==2:actual[row[0]].append(row[1])
            else:malformed.append(row)
        fields={}
        for f,expected in plan["cases"][key]["expected"][1:]:
            values=actual.pop(f,[])
            correct=len(values)==1 and canonical(f,values[0])==canonical(f,expected)
            state=("correct" if correct else "unknown" if values==["UNKNOWN"] else
                   "missing" if not values else "wrong_value" if len(values)==1 else "duplicate")
            fields[f]=dict(expected=expected,received=values,outcome=state,exact=values==[expected])
        exact=header and not malformed and not actual and all(s["exact"] for s in fields.values())
        assert exact==all(info["checks"].values())
        entry.update(header=header,malformed=malformed,extras=dict(actual),fields=fields,exact=exact,
                     equivalent=header and not malformed and not actual and all(s["outcome"]=="correct" for s in fields.values()))
    return {"runs":rows}

def evaluate(stage, write):
    data=grade(stage)
    dest=STUDY/"evaluations"/f"stage-{stage:02}.json"
    if write:
        dest.parent.mkdir(exist_ok=True)
        save(dest,data)
    else:assert read(dest)==data
    return data

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--stage",type=int)
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    counts=Counter()
    for i in ([args.stage] if args.stage else range(1,12)):
        data=evaluate(i,args.write)
        for r in data["runs"]:
            counts.update((r["case"].split("-")[1],v["outcome"]) for v in r.get("fields",{}).values())
    print(dict(counts))
    if args.stage is None:
        from field_summary import compare
        summary=compare(11)
        dest=STUDY/"field-summary.json"
        if args.write:
            save(dest,summary)
        else:
            assert read(dest)==summary
        from venue_results import results as verify_venue
        verify_venue(args.write)
        from pickup_readers import verify as verify_pickup
        verify_pickup(args.write)
        from allocation import verify as verify_allocation
        verify_allocation(args.write)
        from directory_results import verify as verify_directory
        verify_directory(args.write)
