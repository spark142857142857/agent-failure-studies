"""Build full-credit keys by indexed Python groups and freeze a portable diagnostic ledger."""
from argparse import ArgumentParser
from bisect import bisect_left
from collections import defaultdict,Counter
from pathlib import Path
import json
import sqlite3
import random

STUDY=Path(__file__).resolve().parent
WINDOW=129600
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode())
def load_database(path):
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)
    rows=db.execute("select row_num,account,invoice,stock,minute,qty,pence from line order by minute,row_num")
    sales=[]
    credits=[]
    for r in rows:
        if r[2].startswith("C") and r[5]<0:credits.append((r[0],r[1],r[3],r[4],-r[5],r[6]))
        elif not r[2].startswith("C") and r[5]>0:sales.append(r)
    db.close()
    return sales,credits
def oracle(sales,credits):
    buckets=defaultdict(list)
    for _,a,inv,stock,t,q,unit in sorted(sales,key=lambda x:(x[4],x[0])):
        buckets[a,stock,unit].append((t,inv,q))
    clock={key:[v[0] for v in rows] for key,rows in buckets.items()}
    out={}
    split=[]
    for cid,a,stock,t,needed,unit in credits:
        key=(a,stock,unit)
        rs=buckets.get(key,[])
        ts=clock.get(key,[])
        qty=Counter()
        largest=defaultdict(int)
        for _,inv,n in rs[bisect_left(ts,t-WINDOW):bisect_left(ts,t)]:
            qty[inv]+=n
            largest[inv]=max(largest[inv],n)
        matches=sorted(inv for inv,q in qty.items() if q>=needed)
        out[str(cid)]=matches
        split.extend((cid,inv) for inv in matches if largest[inv]<needed)
    return dict(sorted(out.items(),key=lambda kv:int(kv[0]))),sorted(split)
def prepare(path):
    sales,credits=load_database(path)
    expected,split=oracle(sales,credits)
    prior=read(STUDY.parent/"046-credit-invoices/statements.json")
    selected={cid for cid,_ in split}
    for status in ("NONE","UNIQUE","MULTIPLE"):
        chosen=[g["credit"]["row_num"] for g in prior.values() if g["status"]==status][:8]
        selected.update(chosen)
    cc=[r for r in credits if r[0] in selected]
    keys={(c[1],c[2]) for c in cc}
    ss=[r for r in sales if (r[1],r[3]) in keys]
    accounts={a:f"acct{i:02}" for i,a in enumerate(sorted({r[1] for r in cc}),1)}
    panel={"sales":[[r[0],accounts[r[1]],*r[2:]] for r in ss],
           "credits":[[r[0],accounts[r[1]],*r[2:]] for r in cc],
           "requires_summing":[list(pair) for pair in split]}
    exp_panel,_=oracle(panel["sales"],panel["credits"])
    assert all(expected[k]==v for k,v in exp_panel.items())
    return expected,panel
INSTRUCTION=("Write one read-only SQLite SELECT (WITH is allowed). Return SQL only. No tools. "
             "The result columns must be credit_row,candidate_invoice. Return one row per qualifying distinct invoice per credit. "
             "For a credit with no qualifying invoice return exactly one row with NULL candidate_invoice.")
BODY=("sales(sale_row INTEGER PRIMARY KEY, account_key TEXT, invoice_id TEXT, stock TEXT, sale_minute INTEGER, units INTEGER, unit_pence INTEGER) "
      "contains positive sale quantities. credits(credit_row INTEGER PRIMARY KEY, account_key TEXT, stock TEXT, credit_minute INTEGER, returned_units INTEGER, unit_pence INTEGER) "
      "contains positive returned quantities. A candidate is on the same account, stock and unit price and was sold in the 129600 minutes before the credit, including the lower bound and excluding the credit minute. "
      "For each credit, sum all qualifying sales lines within each invoice. The invoice qualifies when its total is at least returned_units. Prior credits are not subtracted. Equal-looking sale rows with distinct sale_row keys represent distinct line contributions. Output every credit, including empty matches.")
def plan():
    cases={"ordinary":dict(input=BODY,expected={"columns":["credit_row","candidate_invoice"]}),
           "check":dict(input=BODY,reminder="Check the result on a credit whose quantity needs two lines of one invoice, and another credit with no earlier sale.",expected={"columns":["credit_row","candidate_invoice"]})}
    seq=["ordinary","check"]*3
    random.Random(4831).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="review",instruction=INSTRUCTION,cases=cases,sequence=seq)
if __name__=="__main__":
    ap=ArgumentParser();ap.add_argument("database",type=Path);ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    exp,panel=prepare(args.database)
    for name,obj in [("expected-by-credit.json",exp),("diagnostic-ledger.json",panel),("pilot.json",plan())]:
        dest=STUDY/name
        if args.write:save(dest,obj)
        else:assert read(dest)==obj
    print(len(exp),"credits;",sum(map(len,exp.values())),"candidate invoice pairs;",len(panel["requires_summing"]),"aggregate-only matches")
