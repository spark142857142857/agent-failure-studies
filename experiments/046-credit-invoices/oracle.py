"""Check each candidate set and signed amount with a separate SQL implementation."""
import sqlite3
from prepare import STUDY,WIDTH,read,build,status,money
def verify():
    groups=read(STUDY/"statements.json")
    assert build(groups)==read(STUDY/"pilot.json")
    db=sqlite3.connect(":memory:")
    db.execute("create table line(account,invoice,minute,stock,quantity,pence)")
    for key,g in groups.items():
        db.executemany("insert into line values(?,?,?,?,?,?)",[(key,l["invoice"],l["minute"],l["stock"],l["qty"],l["pence"]) for l in g["lines"]])
    agg={}
    for key,g in groups.items():
        c=g["credit"]
        query="""select invoice from line where account=? and minute>=? and minute<? and stock=? and pence=? and
                 quantity>0 and invoice not like 'C%' group by invoice having sum(quantity)>=? order by invoice"""
        ids=[s[0] for s in db.execute(query,(key,c["minute"]-WIDTH,c["minute"],c["stock"],c["pence"],-c["qty"]))]
        assert ids==g["candidates"] and status(ids)==g["status"]
        amount=db.execute("select ?*?",(c["qty"],c["pence"])).fetchone()[0]
        agg[key]=(ids,money(amount))
    return agg
if __name__=="__main__":print(len(verify()),"credit entries independently verified")
