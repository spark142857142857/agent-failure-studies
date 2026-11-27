"""Rebuild locally released shop excerpts and read submitted desk totals or SELECTs."""
import argparse
import hashlib
import json
import re
import sqlite3
from collections import Counter
from contextlib import closing
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE_SHA="43465a06f2ccf7c8b5bd2892bc7debfb52f97487934fe93b16ae4c3936424676d"
HEADER=["invoice","sku","description","quantity","unit_pence"]
SCHEMA="invoice TEXT, sku TEXT, description TEXT, quantity INTEGER, unit_pence INTEGER"
FUNCS={"sum","total","round","abs","count","min","max","coalesce","ifnull","lower","upper","cast","nullif"}
WORK=[
 ("invoice-extension","Invoice line extensions","invoices","What is the value in pounds of all lines shown, at their posted unit prices?","money"),
 ("dispatch-piece-count","Dispatch piece count","invoices","How many physical pieces do the shown lines represent, counting quantities, with postage excluded?","count"),
 ("combined-pick","Combining repeated pick lines","repeat","How many pieces of stock code {target} should we pick across the shown entries for that code?","count"),
 ("signed-statement","Statement after credits","days","How many pounds is the net movement on this extract, including the signed credit entries?","money"),
 ("goods-without-post","Goods apart from carriage","post","What is the value in pounds of the goods shown? Carriage uses stock code POST and is recorded separately.","money"),
 ("credited-pieces","Returned pieces on a mixed statement","days","How many pieces were credited back on this statement, excluding postage? Give the number of returned pieces as a positive quantity.","count"),
]

def sql_value(sql,rows,functions=None):
    if not isinstance(sql,str) or len(sql)>4000:
        raise ValueError("No usable query")
    functions=FUNCS if functions is None else functions
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE lines ("+SCHEMA+")")
        db.executemany("INSERT INTO lines VALUES (?,?,?,?,?)",rows)
        db.execute("PRAGMA query_only=ON")
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536)
        def authorize(action,a,b,db_name,origin):
            allowed=(action==sqlite3.SQLITE_SELECT or
                     (action==sqlite3.SQLITE_READ and a=="lines") or
                     (action==sqlite3.SQLITE_FUNCTION and b in functions))
            return sqlite3.SQLITE_OK if allowed else sqlite3.SQLITE_DENY
        db.set_authorizer(authorize)
        db.set_progress_handler(lambda:1,100000)
        result=db.execute(sql).fetchmany(2)
        if len(result)!=1 or len(result[0])!=1:raise ValueError("One value required")
        return result[0][0]

def actual(reply,e,functions=None):
    if e["arm"]=="query":
        sql=reply.strip()
        if sql.startswith("```"):
            m=re.fullmatch(r"```(?:sql|sqlite)?\s*\n(.*?)\n```",sql,re.S|re.I)
            if m:sql=m[1]
        return sql_value(sql,e["rows"],functions)
    match=re.fullmatch(r"\s*[£]?\s*([-+]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?)\s*(?:GBP|pounds?|pieces?|units?)?\.?\s*",reply,re.I)
    if not match:raise ValueError("No single submitted value")
    return match[1].replace(",","")

def score(reply,e):
    try:
        v=Decimal(str(actual(reply,e)))
        return {"number_received":v.is_finite(),"matches_ledger":v.is_finite() and abs(v-Decimal(e["value"]))<Decimal("0.000001")}
    except (ValueError,TypeError,InvalidOperation,sqlite3.Error):
        return {"number_received":False,"matches_ledger":False}

def order_key(rows,tag):
    return hashlib.sha256((tag+"|"+json.dumps(rows,ensure_ascii=False)).encode()).digest()

def target_value(i,rows):
    goods=[r for r in rows if r[1]!="POST"]
    counts=Counter(r[1] for r in goods)
    repeated=sorted(k for k,v in counts.items() if v>1)
    target=repeated[0] if repeated else ""
    if i in (0,3):
        value=sum(r[3]*r[4] for r in rows)
        sql="SELECT SUM(quantity*unit_pence)/100.0 FROM lines"
    elif i==1:
        value=sum(r[3] for r in goods)
        sql="SELECT SUM(quantity) FROM lines WHERE sku <> 'POST'"
    elif i==2:
        value=sum(r[3] for r in rows if r[1]==target)
        sql="SELECT SUM(quantity) FROM lines WHERE sku='"+target+"'"
    elif i==4:
        value=sum(r[3]*r[4] for r in goods)
        sql="SELECT SUM(quantity*unit_pence)/100.0 FROM lines WHERE sku <> 'POST'"
    else:
        value=sum(-r[3] for r in goods if r[3]<0)
        sql="SELECT -SUM(quantity) FROM lines WHERE quantity<0 AND sku <> 'POST'"
    answer=Decimal(value)/100 if WORK[i][-1]=="money" else Decimal(value)
    assert abs(Decimal(str(sql_value(sql,rows)))-answer)<Decimal(".000001")
    return target,str(answer)

def make(data_dir):
    r=lambda name:json.loads((data_dir/("shop-"+name+".json")).read_bytes())
    invoices=r("invoices");days=r("days")
    allowed=lambda row:row[1]=="POST" or bool(re.fullmatch(r"[0-9]{4,6}[A-Za-z]{0,3}",row[1]))
    invoices=[rows for rows in invoices if all(allowed(row) for row in rows)]
    days=[rows for rows in days if all(allowed(row) for row in rows) and any(row[3]<0 and row[1]!="POST" for row in rows)]
    pools={"invoices":invoices,"days":days,"post":[rows for rows in invoices if any(r[1]=="POST" for r in rows)],
           "repeat":[rows for rows in invoices if any(v>1 for v in Counter(r[1] for r in rows if r[1]!="POST").values())]}
    used=set()
    for i,(slug,title,pool,question,unit) in enumerate(WORK):
        selected=[]
        for rows in sorted(pools[pool],key=lambda r:order_key(r,slug)):
            invoice_ids={r[0] for r in rows}
            if invoice_ids & used:continue
            used.update(invoice_ids);selected.append(rows)
            if len(selected)==24:break
        assert len(selected)==24,(slug,len(selected))
        folder=HERE.parent/f"{1043+i}-{slug}"
        for arm in ("direct","query"):
            for band,records in (("pilot",selected[:12]),("reserved",selected[12:])):
                cases={}
                for j,rows in enumerate(records,1):
                    target,val=target_value(i,rows)
                    base=("The shop sent this extract from its posting journal. Unit prices are in pence (100 pence per pound). "
                          "Work on the lines shown.\n"+json.dumps([HEADER]+rows,ensure_ascii=False)+"\n\n"+question.format(target=target))
                    instruction=("Enter the single numeric answer in the desk's amount or quantity field. Read the worksheet as supplied. No tools."
                                 if arm=="direct" else "Use the desk's SQLite calculator. Supply one read-only SELECT returning the requested numeric value. "
                                 "The table is lines ("+SCHEMA+"). No other tools.")
                    cases[f"extract{j:02}"]={"input":base,"expected":{"arm":arm,"rows":rows,"value":val,"unit":unit}}
                spec={"instruction":instruction,"model":"gpt-6.2-astra","effort":"medium","kind":"shop-ledger",
                      "cases":cases,"sequence":list(cases),"task":title,"source":"UCI Online Retail, Daqing Chen, DOI 10.24432/C5BW33, CC BY 4.0"}
                yield folder/(band+("-sql" if arm=="query" else "")+".json"),spec

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("--write",action="store_true");a=ap.parse_args()
    for path,spec in make(a.source):
        if a.write:
            path.parent.mkdir(exist_ok=True);path.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
