"""Recompute primary whole-reply outcomes and, separately, fenced-payload diagnostics."""
import argparse
import json
from pathlib import Path
from collections import Counter
from design import BASE, EXPERIMENTS, write_json
from recipient import grade


def read(path):
    return json.loads(path.read_bytes())


def studies():
    return sorted(p for p in EXPERIMENTS.iterdir() if p.name[:3].isdigit() and 151<=int(p.name[:3])<=200)


def evaluate(folder,batch):
    spec=read(folder/(batch+".json"))
    out=[]
    for i,key in enumerate(spec["sequence"],1):
        run=folder/"runs"/batch/f"{i:02}-{key}"
        rec=read(run/"result.json")
        assert rec["case"]==key and rec["status"] in {"completed","interrupted"},run
        row={"run":run.name,"case":key,"status":rec["status"]}
        if rec["status"]=="completed":
            row.update(grade(spec["reader"],(run/"response.txt").read_bytes().decode(),spec["cases"][key]["expected"]))
        out.append(row)
    return out


def repeat_plan(folder):
    spec=read(folder/"pilot.json")
    rows=evaluate(folder,"pilot")
    miss=next((x["case"] for x in rows if "direct" in x and not x["direct"]["pass"]),None)
    if miss is None:return None
    good=next((x["case"] for x in rows if "direct" in x and x["direct"]["pass"]),None)
    chosen=[v for v in (miss,good) if v is not None]
    seq=chosen+chosen[::-1]+chosen
    return {**spec,"cases":{k:spec["cases"][k] for k in chosen},"sequence":seq,
            "design":"Exact fresh repeats of the first completed pilot miss and first completed pass, three times each where available. Selection uses primary whole-reply outcomes. Original pilot grades are retained."}


def tally(rows):
    count=Counter(turns=len(rows))
    for row in rows:
        if row["status"]=="interrupted":count["interrupted"]+=1
        elif row["direct"]["pass"]:count["passed"]+=1
        elif row["unfenced"] and row["unfenced"]["pass"]:count["fence_only"]+=1
        else:count["other_miss"]+=1
    return dict(count)


def full(write=False):
    summary={}
    for folder in studies():
        totals={}
        for location in sorted((folder/"runs").iterdir()):
            batch=location.name
            data=evaluate(folder,batch)
            dest=folder/"evaluations"/(batch+".json")
            if write:dest.parent.mkdir(exist_ok=True);write_json(dest,{"runs":data})
            else:assert read(dest)=={"runs":data},dest
            totals[batch]=tally(data)
        repeat=repeat_plan(folder)
        if repeat:assert read(folder/"repeat.json")==repeat
        summary[folder.name]=totals
    target=BASE.parents[1]/"reports/round-151-200.json"
    if write:write_json(target,summary)
    else:assert read(target)==summary
    counts=Counter()
    for group in summary.values():
        for vals in group.values():counts.update(vals)
    print(dict(counts))
    return summary


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["write","verify","register-repeats"]);action=ap.parse_args().action
    if action=="register-repeats":
        for folder in studies():
            spec=repeat_plan(folder)
            if spec:
                target=folder/"repeat.json"
                if target.exists():assert spec==read(target)
                else:write_json(target,spec)
                print(folder.name,spec["sequence"][:2])
    else:full(action=="write")
