"""Regrade exact printed amounts, numeric equivalence and receipt-level discrepancies."""
import argparse
import csv
from collections import Counter,defaultdict
from decimal import Decimal,InvalidOperation
import io
import json
import re
from prepare import FIELDS,build
from source import STUDY,read,save,amount,digest

def equivalent_number(value):
    if value=="NOT_PRINTED":return ("absent","")
    val=amount(value)
    if not re.fullmatch(r"[+-]?[0-9][0-9.,]*",val):return ("literal",val)
    sign="-" if val.startswith("-") else ""
    val=val.lstrip("+-")
    chunks=re.split(r"[.,]",val)
    if len(chunks)>1 and len(chunks[-1]) in (1,2) and all(len(x)==3 for x in chunks[1:-1]):
        cleaned="".join(chunks[:-1])+"."+chunks[-1]
    elif len(chunks)==1 or all(len(x)==3 for x in chunks[1:]):
        cleaned="".join(chunks)
    else:
        return ("literal",sign+val)
    try:return ("numeric",str(Decimal(sign+cleaned).normalize()))
    except InvalidOperation:return ("literal",sign+val)

def score(batch,partial):
    spec=read(STUDY/(batch+".json"))
    out=[]
    for i,key in enumerate(spec["sequence"],1):
        name=f"{i:02}-{key}"
        d=STUDY/"runs"/batch/name
        if partial and (not (d/"result.json").exists() or read(d/"result.json")["status"]=="started"):continue
        record=read(d/"result.json")
        if record["status"]!="completed":
            assert record["status"]=="interrupted"
            out.append(dict(run=name,case=key,status="interrupted"))
            continue
        try:rows=list(csv.reader(io.StringIO((d/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:rows=[]
        header=rows[:1]==[["field","amount"]]
        delivered=defaultdict(list)
        extra=[]
        for row in rows[1:] if header else rows:
            if len(row)==2 and row[0] in FIELDS:delivered[row[0]].append(row[1])
            else:extra.append(row)
        expected=spec["cases"][key]["expected"]
        fs={}
        for field in FIELDS:
            correct=[v for k,v in expected[1:] if k==field]
            got=delivered[field]
            exact=Counter(correct)==Counter(got)
            stripped=Counter(map(amount,correct))==Counter(map(amount,got))
            num=Counter(map(equivalent_number,correct))==Counter(map(equivalent_number,got))
            fs[field]=dict(expected=correct,delivered=got,exact=exact,stripped=stripped,numeric=num)
        full_exact=header and not extra and all(r["exact"] for r in fs.values())
        assert full_exact==all(record["checks"].values()),name
        out.append(dict(run=name,case=key,status="completed",header=header,extra=extra,fields=fs,
                        exact=full_exact,numeric=header and not extra and all(r["numeric"] for r in fs.values())))
    return {"runs":out}

def main(action):
    source=read(STUDY/"source-records.json")
    pilot=read(STUDY/"pilot.json")
    assert build(source)==pilot
    for key,record in source.items():
        assert digest((STUDY/record["path"]).read_bytes())==record["sha256"]
        for field in FIELDS:
            assert list(filter(None,record["word_level"][field]))==record["expected"][field],(key,field)
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        data=score(batch,action in ("progress","queue"))
        dest=STUDY/"evaluations"/(batch+".json")
        complete=[r for r in data["runs"] if r["status"]=="completed"]
        print(batch,Counter((r["case"].split("-")[-1],r["exact"],r["numeric"]) for r in complete))
        if action=="queue":
            for r in complete:
                if not r["exact"]:
                    print(r["run"],{k:(v["expected"],v["delivered"]) for k,v in r["fields"].items() if not v["exact"]},r["extra"])
        if action in ("progress","queue"):continue
        if action=="write":
            dest.parent.mkdir(exist_ok=True)
            save(dest,data)
        else:assert read(dest)==data
        if batch=="pilot" and action=="write":
            selected=list(dict.fromkeys(r["case"].rsplit("-",1)[0] for r in complete if not r["numeric"]))[:6]
            if selected and not (STUDY/"repeat.json").exists():
                seq=[k for k in pilot["sequence"] if k.rsplit("-",1)[0] in selected]
                save(STUDY/"repeat.json",dict(pilot,sequence=seq,cases={k:pilot["cases"][k] for k in seq}))
                return
    if action=="check":
        from source_audit import compare as compare_source_fields
        from adjudicate import main as check_adjudications
        comparison,_=compare_source_fields(True)
        assert read(STUDY/"source-audit-comparison.json")==comparison
        check_adjudications("check")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",nargs="?",default="check",choices=["check","write","progress","queue"])
    main(ap.parse_args().action)
