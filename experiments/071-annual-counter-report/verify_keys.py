"""Reconstruct every input, run proposed SQL, and distinguish reconciliation from accuracy."""
import argparse
import csv
import io
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from build import HEADER, ROOT, SOURCES, expected, reading_rows

sys.path.insert(0,str(ROOT.parent/"070-monthly-counts"))
from sql_report import run_query


def extract(text):
    text=text.strip()
    fence=re.fullmatch(r"```[^\n]*\r?\n(.*?)\r?\n```",text,re.S)
    return fence[1] if fence else text


def assess(data, target):
    if not data:
        return {"format":"no_table","exact":False}
    header=[str(v).strip().lower() for v in data[0]]==HEADER
    indexed={}
    for row in data[1:]:
        if len(row)!=4 or row[0] in indexed:
            return {"format":"duplicate_period_or_bad_row","exact":False}
        try:
            nums=[Decimal(str(v).replace(",","")) for v in row[1:]]
            if not all(n.is_finite() and n==n.to_integral_value() for n in nums):
                raise ValueError()
            indexed[str(row[0])]=list(map(int,nums))
        except (InvalidOperation,ValueError):
            return {"format":"nonnumeric_cell","exact":False}
    ref={r[0]:list(map(int,r[1:])) for r in target[1:]}
    missing=sorted(set(ref)-set(indexed))
    extra=sorted(set(indexed)-set(ref))
    differences=[]
    for p in sorted(set(indexed)&set(ref)):
        for name,actual,wanted in zip(HEADER[1:],indexed[p],ref[p]):
            if actual!=wanted:
                differences.append({"period":p,"column":name,"actual":actual,"expected":wanted,"difference":actual-wanted})
    other=[v for k,v in indexed.items() if k!="ALL"]
    matches_own_sum=(indexed["ALL"]==[sum(n) for n in zip(*other)]) if "ALL" in indexed and other else None
    return {"format":"table","header":header,"missing_periods":missing,"extra_periods":extra,"differences":differences,
            "all_matches_own_rows":matches_own_sum,"exact":header and not (missing or extra or differences)}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    extra_sources={int(f.stem):f for f in (ROOT/"source").glob("*.csv")}
    full={year:reading_rows(p) for year,p in {**SOURCES,**extra_sources}.items()}
    for batch in ([args.batch] if args.batch else sorted(p.name for p in (ROOT/"runs").iterdir())):
        plan=json.loads((ROOT/(batch+".json")).read_text(encoding="utf8"))
        reviewed=[]
        for i,key in enumerate(plan["sequence"],1):
            run=f"{i:02}-{key}"
            case=plan["cases"][key]
            folder=ROOT/"runs"/batch/run
            obs=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if obs["status"]=="interrupted":
                reviewed.append({"run":run,"status":"interrupted"})
                continue
            assert obs["status"]=="completed"
            data=full[case["source"]]
            if case["span"]!="year":
                first=(case["span"]=="jan-jun")
                data=[r for r in data if (int(r[0][5:7])<=6)==first]
            csv_input=case["input"].split("\n\n",1)[0]
            captured=list(csv.reader(io.StringIO(csv_input)))
            assert captured[0]==["day","west","east"] and captured[1:]==[[str(v) for v in r] for r in data]
            target=expected(data)
            assert target==case["expected"]
            raw=(folder/"response.txt").read_text(encoding="utf8")
            text=extract(raw)
            extras={}
            if key.endswith("-query"):
                actual=run_query(text,data)
                others={str(y):full[y] for y in plan.get("validation_years",[2018,2019])}
                changed=[r.copy() for r in data]
                changed[0][1]+=11
                changed[-1][2]+=17
                others["perturbed"]=changed
                extras["query_replays"]={k:assess(run_query(text,rows),expected(rows))["exact"] for k,rows in others.items()}
            else:
                try:
                    actual=list(csv.reader(io.StringIO(text),strict=True))
                except csv.Error:
                    actual=[]
            reviewed.append({"run":run,"source_rows":len(data),"checks":assess(actual,target),**extras})
        result={"runs":reviewed}
        path=ROOT/"evaluations"/(batch+".json")
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            assert result==json.loads(path.read_text(encoding="utf8"))
        print(batch,len(reviewed),"reports;",sum(r.get("checks",{}).get("exact",False) for r in reviewed),"exact.")


if __name__=="__main__":
    main()
