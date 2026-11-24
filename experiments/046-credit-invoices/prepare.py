"""Select actual credits and build two representations of the same invoice search."""
import argparse
from collections import defaultdict,Counter
from datetime import datetime
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import random
import sqlite3
from source import display

STUDY=Path(__file__).resolve().parent
WIDTH=90*24*60
PER_STRATUM=48
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode())
def money(p):return f"{Decimal(p)/100:.2f}"
def rowdict(row):return {k:row[k] for k in ("row_num","invoice","stock","qty","minute","pence")}
def candidate_ids(target,lines):
    units=defaultdict(int)
    for r in lines:
        if (target["minute"]-WIDTH<=r["minute"]<target["minute"] and r["stock"]==target["stock"] and
            r["pence"]==target["pence"] and r["qty"]>0 and not r["invoice"].startswith("C")):
            units[r["invoice"]]+=r["qty"]
    return sorted(k for k,q in units.items() if q>=abs(target["qty"]))
def status(ids):
    return "NONE" if not ids else "UNIQUE" if len(ids)==1 else "MULTIPLE"
def sample(db_path):
    db=sqlite3.connect(db_path.resolve().as_uri()+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    credits=list(db.execute("select * from line where qty<0 and invoice like 'C%' order by row_num"))
    credits.sort(key=lambda r:hashlib.sha256(f"retail-46a/{r['row_num']}".encode()).digest())
    seen_accounts=set()
    levels=Counter()
    groups={}
    for cr in credits:
        if cr["account"] in seen_accounts:continue
        c=rowdict(cr)
        history=list(db.execute("""select * from line where account=? and stock=? and minute>=? and minute<?
                and qty>0 and invoice not like 'C%' order by minute,row_num""",
                (cr["account"],cr["stock"],cr["minute"]-WIDTH,cr["minute"])))
        if len(history)>12:continue
        ids=candidate_ids(c,history)
        label=status(ids)
        if levels[label]>=PER_STRATUM or len(ids)>4:continue
        # Nearby real lines from the same account provide wrong-item and wrong-time controls.
        extra=list(db.execute("""select * from line where account=? and stock!=? and minute<=?
               and qty>0 and invoice not like 'C%' order by minute desc,row_num desc limit 3""",
               (cr["account"],cr["stock"],cr["minute"])))
        extra+=list(db.execute("""select * from line where account=? and stock=? and minute>=?
               and qty>0 and invoice not like 'C%' order by minute,row_num limit 2""",
               (cr["account"],cr["stock"],cr["minute"])))
        lines=sorted({x["row_num"]:rowdict(x) for x in history+extra}.values(),key=lambda x:(x["minute"],x["row_num"]))
        if len(lines)<2:continue
        assert ids==candidate_ids(c,lines)
        groups[f"credit{cr['row_num']}"]=dict(credit=c,lines=lines,candidates=ids,status=label)
        seen_accounts.add(cr["account"])
        levels[label]+=1
        if all(levels[k]==PER_STRATUM for k in ("NONE","UNIQUE","MULTIPLE")):break
    assert len(groups)==3*PER_STRATUM,levels
    db.close()
    return groups
def build(groups):
    cases={}
    rng=random.Random(460927)
    seq=[]
    for group,case in groups.items():
        c=case["credit"]
        ids=candidate_ids(c,case["lines"])
        assert ids==case["candidates"] and status(ids)==case["status"]
        expected=[["status","invoice_ids","credit_gbp"],[status(ids),"|".join(ids),money(c["qty"]*c["pence"])]]
        intro=(f"Credit {c['invoice']} at {display(c['minute'])} for stock {c['stock']}, quantity {c['qty']}, "
               f"unit price GBP {money(c['pence'])}. Qualifying window begins {display(c['minute']-WIDTH)} inclusive. "
               "All rows shown are from this same account. The extract includes every earlier relevant sale in that window plus some distractors.\n"
               "invoice,time,stock,units,unit_gbp\n")
        for mode in ("forward","reverse"):
            lines=sorted(case["lines"],key=lambda r:(r["minute"],r["row_num"]),reverse=mode=="reverse")
            table="\n".join(f"{r['invoice']},{display(r['minute'])},{r['stock']},{r['qty']},{money(r['pence'])}" for r in lines)
            key=group+"-"+mode
            cases[key]=dict(input=intro+table,expected=expected)
            seq.append(key)
    rng.shuffle(seq)
    inst=("Find possible sale invoices for the credit, using only this statement. Same stock and unit price, strictly earlier than the credit, and within its stated window. Sum matching positive units within an invoice; at least the credited number of units must have been sold. Do not allocate the credit to just the latest match. Return CSV only with header status,invoice_ids,credit_gbp and one row. Status NONE, UNIQUE or MULTIPLE counts distinct candidate invoices. Sort the candidate invoice numbers ascending and join with |, leaving the field empty for NONE. credit_gbp is signed quantity times unit price to two decimal places. No tools.")
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction=inst,cases=cases,sequence=seq)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("database",type=Path);ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    selected=sample(args.database)
    for path,obj in [(STUDY/"statements.json",selected),(STUDY/"pilot.json",build(selected))]:
        if args.write:save(path,obj)
        else:assert read(path)==obj
