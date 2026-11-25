"""Compare original CSV reports and execute model SELECTs on all original monthly inputs."""
import argparse
import csv
import io
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

from build import SOURCE, months, totals
from sql_report import run_query

ROOT=Path(__file__).resolve().parent
COLUMNS=["day_type","west","east"]


def unwrap(text):
    clean=text.strip()
    fence=re.fullmatch(r"```[^\n]*\r?\n(.*?)\r?\n```",clean,re.S)
    return fence[1] if fence else clean


def check(table,wanted):
    if not table:
        return {"header":False,"groups":False,"differences":None}
    header=[str(c).strip().lower() for c in table[0]]==COLUMNS
    groups={}
    for row in table[1:]:
        if len(row)!=3:
            return {"header":header,"groups":False,"differences":None}
        k=str(row[0]).strip().lower()
        if k in groups:
            return {"header":header,"groups":False,"differences":None}
        try:
            numbers=[Decimal(str(v).replace(",","")) for v in row[1:]]
            if not all(v.is_finite() and v==v.to_integral_value() for v in numbers):
                raise ValueError()
            groups[k]=[int(v) for v in numbers]
        except (ValueError,InvalidOperation):
            return {"header":header,"groups":False,"differences":None}
    if set(groups)!={r[0] for r in wanted[1:]}:
        return {"header":header,"groups":False,"differences":None}
    diffs={}
    for k,a,b in wanted[1:]:
        for col,actual,target in zip(("west","east"),groups[k],(int(a),int(b))):
            if actual!=target:
                diffs[k+"_"+col]={"expected":target,"actual":actual,"difference":actual-target}
    return {"header":header,"groups":True,"differences":diffs}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    full=months(SOURCE.read_bytes())
    for src in (ROOT/"source").glob("*.csv"):
        full.update(months(src.read_bytes()))
    for period,rows in full.items():
        canonical=run_query("SELECT day_type, SUM(west) AS west, SUM(east) AS east FROM readings GROUP BY day_type",rows)
        assert check(canonical,totals(rows))["differences"]=={},period
    for batch in ([args.batch] if args.batch else sorted(p.name for p in (ROOT/"runs").iterdir())):
        plan=json.loads((ROOT/(batch+".json")).read_text(encoding="utf8"))
        # Use only preregistered validation months, even if another year is downloaded later.
        validation=plan.get("validation_months",[f"2019-{m:02}" for m in range(1,13)])
        reports=[]
        for i,key in enumerate(plan["sequence"],1):
            run=f"{i:02}-{key}"
            folder=ROOT/"runs"/batch/run
            record=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if record["status"]=="interrupted":
                reports.append({"run":run,"status":"interrupted"})
                continue
            assert record["status"]=="completed"
            case=plan["cases"][key]
            period=case.get("period",key[:7])
            rows=full[period]
            assert case["expected"]==totals(rows)
            raw=(folder/"response.txt").read_text(encoding="utf8")
            clean=unwrap(raw)
            if key.endswith("-query"):
                table=run_query(clean,rows)
                other={m:check(run_query(clean,full[m]),totals(full[m])) for m in validation if m!=period}
                changed=[r.copy() for r in rows]
                changed[0][2]+=7
                changed[-1][3]+=13
                other["perturbed"]=check(run_query(clean,changed),totals(changed))
                extras={"query_replays":{m:v["groups"] and v["header"] and v["differences"]=={} for m,v in other.items()}}
            else:
                try:
                    table=list(csv.reader(io.StringIO(clean),strict=True))
                except csv.Error:
                    table=[]
                extras={}
            reports.append({"run":run,"row_count":len(rows),"fenced":raw.strip()!=clean,
                            "checks":check(table,case["expected"]),**extras})
        out={"runs":reports}
        path=ROOT/"evaluations"/(batch+".json")
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(out,indent=2)+"\n").encode())
        else:
            assert out==json.loads(path.read_text(encoding="utf8"))
        print(batch,len(reports),"turns;",sum(r.get("checks",{}).get("differences")=={} and
               r.get("checks",{}).get("header") for r in reports),"exact semantic reports.")


if __name__=="__main__":
    main()
