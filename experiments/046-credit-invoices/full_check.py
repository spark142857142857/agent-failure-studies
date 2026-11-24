"""Verify the frozen statements against all retained rows in the original workbook relation."""
import argparse
import sqlite3
from pathlib import Path
from prepare import STUDY,WIDTH,read
from oracle import verify

def check(database):
    expected=verify()
    groups=read(STUDY/"statements.json")
    db=sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True)
    accounts=set()
    for name,g in groups.items():
        target=g["credit"]
        account=db.execute("select account from line where row_num=?",(target["row_num"],)).fetchone()[0]
        assert account not in accounts
        accounts.add(account)
        ids=[r[0] for r in db.execute("""
           select invoice from line where account=? and qty>0 and invoice not like 'C%'
           and minute>=? and minute<? and stock=? and pence=?
           group by invoice having sum(qty)>=? order by invoice""",
           (account,target["minute"]-WIDTH,target["minute"],target["stock"],target["pence"],abs(target["qty"])))]
        assert ids==expected[name][0],name
        for r in [target,*g["lines"]]:
            original=db.execute("select row_num,invoice,stock,qty,minute,pence,account from line where row_num=?",(r["row_num"],)).fetchone()
            assert original==(*[r[k] for k in ("row_num","invoice","stock","qty","minute","pence")],account)
    print(len(accounts),"distinct accounts, all displayed lines and all full-ledger candidate sets verified")
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("database",type=Path);check(ap.parse_args().database)
