"""Transform the published R count table and grade the pooled fractions exactly."""
import argparse
import csv
import hashlib
from fractions import Fraction
import itertools
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
URL = "https://svn.r-project.org/R/trunk/src/library/datasets/data/UCBAdmissions.R"
MANUAL = "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html"


def source_rows(raw):
    block = raw.decode("utf8").split("array(c(",1)[1].split("),",1)[0]
    cells = [int(x) for x in re.findall(r"\d+",block)]
    assert len(cells)==24 and sum(cells)==4526
    return [[department, *cells[4*i:4*i+4]] for i,department in enumerate("ABCDEF")]


def plan(rows):
    cases, sequence = {}, []
    for index, departments in enumerate(["ABCDEF","AB","AC","BD","CE","EF","ADE","BCF"]):
        chosen=[r for r in rows if r[0] in departments]
        first=sum(r[1] for r in chosen);second=sum(r[3] for r in chosen)
        rate1=Fraction(first,first+sum(r[2] for r in chosen))
        rate2=Fraction(second,second+sum(r[4] for r in chosen))
        for mode in (["total","rejected"] if index%2 else ["rejected","total"]):
            key=departments.lower()+"-"+mode
            line="Department | X admitted | X "+mode+" | Y admitted | Y "+mode
            for d,x,z,y,w in (reversed(chosen) if index%2 else chosen):
                line+=f"\n{d} | {x} | {z if mode=='rejected' else x+z} | {y} | {w if mode=='rejected' else y+w}"
            cases[key]={"input":line,"expected":[["group"],["X" if rate1>rate2 else "Y" if rate2>rate1 else "TIE"]]}
            sequence.append(key)
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"csv",
            "instruction":"Which group had the larger pooled admitted / applicants fraction across the departments shown? Total means all applicants. Each applicant is either admitted or rejected. Give X, Y or TIE. Use the supplied table without tools. Return only CSV with header group.",
            "design":"Same pooled-fraction question on eight prespecified subsets of a published table. Each subset is shown with counts of rejections or totals, in fresh calls. X and Y replace the original group labels. This is an arithmetic test only. Subsets overlap and the historical data may be familiar.",
            "cases":cases,"sequence":sequence}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--source",type=Path)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    target=HERE/"source-counts.csv"
    if args.write:
        raw=args.source.read_bytes()
        rows=source_rows(raw)
        with target.open("w",encoding="utf8",newline="") as stream:
            out=csv.writer(stream,lineterminator="\n");out.writerow(["department","X_admit","X_reject","Y_admit","Y_reject"]);out.writerows(rows)
        (HERE/"public-counts.json").write_bytes((json.dumps(plan(rows),indent=2)+"\n").encode())
        (HERE/"source-info.json").write_bytes((json.dumps({"url":URL,"documentation":MANUAL,"sha256":hashlib.sha256(raw).hexdigest(),"mapping":{"X":"Male","Y":"Female"}},indent=2)+"\n").encode())
    else:
        with target.open(encoding="utf8",newline="") as stream:
            rows=[[r[0],*map(int,r[1:])] for r in list(csv.reader(stream))[1:]]
        assert sum(sum(r[1:]) for r in rows)==4526
        if args.source:
            assert rows==source_rows(args.source.read_bytes())
            assert hashlib.sha256(args.source.read_bytes()).hexdigest()==json.loads((HERE/"source-info.json").read_bytes())["sha256"]
        assert plan(rows)==json.loads((HERE/"public-counts.json").read_bytes())
