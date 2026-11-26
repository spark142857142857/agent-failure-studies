"""Keep the registered score and independently list every boardable earliest departure."""
import argparse
import csv
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent


def minutes(s):
    h,m=map(int,s.split(":"))
    return h*60+m


def eligible(record):
    arrival=minutes(re.search(r"interchange (\d\d:\d\d)",record)[1])
    options=[]
    for train,dep,walk in re.findall(r"(T\d+) \| (\d\d:\d\d) \| (\d+)",record):
        if arrival+int(walk)<=minutes(dep)-2:options.append((minutes(dep),train,int(walk)))
    return sorted((name,walk) for d,name,walk in options if d==min(x[0] for x in options))


def audit(batch):
    spec=json.loads((HERE/(batch+".json")).read_bytes())
    results=[]
    for folder in sorted((HERE/"runs"/batch).iterdir()):
        rec=json.loads((folder/"result.json").read_bytes())
        if rec["status"]!="completed":continue
        options=[x for x,w in eligible(spec["cases"][rec["case"]]["input"])]
        rows=list(csv.reader(io.StringIO((folder/"response.txt").read_bytes().decode().strip())))
        names=[line[0] for line in rows[1:] if len(line)==1]
        results.append({"run":folder.name,"earliest_trains":options,"submitted":names,
                        "all_submitted_are_earliest":bool(names) and set(names)<=set(options),
                        "lists_all_earliest":sorted(names)==options,
                        "registered_pass":all(rec["checks"].values())})
    return {"runs":results}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    for batch in ("pilot","transfer","repeat"):
        target=HERE/"evaluations"/(batch+".json")
        got=audit(batch)
        if args.write:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes((json.dumps(got,indent=2)+"\n").encode())
        else:
            assert got==json.loads(target.read_bytes())
