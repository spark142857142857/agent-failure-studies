"""Execute captured check-in queries on isolated in-memory SQLite sheets."""
import argparse
import collections
import hashlib
import json
import re
import sqlite3

from sheets import HERE, test_sheets


HEADERS=["invite_id","display_name","rsvp","party_size"]
FUNCTIONS=set("""lower upper trim ltrim rtrim nullif ifnull coalesce iif count max min sum total
                  row_number rank dense_rank first_value last_value lag lead length substr substring
                  replace printf format abs round datetime date julianday typeof group_concat""".split())


def reader(action,a,b,_db,_trigger):
    if action in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_RECURSIVE):
        return sqlite3.SQLITE_OK
    if action==sqlite3.SQLITE_READ and a in ("invites","responses"):
        return sqlite3.SQLITE_OK
    if action==sqlite3.SQLITE_FUNCTION and (b or "").lower() in FUNCTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def sql_text(reply):
    value=reply.strip()
    fenced=re.fullmatch(r"```(?:sql|sqlite)?\s*\n(.*?)\n```",value,flags=re.S|re.I)
    return (fenced.group(1).strip(),False) if fenced else (value,True)


def execute(query,invites,responses):
    db=sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE invites(invite_id INTEGER PRIMARY KEY,display_name TEXT NOT NULL,email TEXT)")
        db.execute("CREATE TABLE responses(response_id INTEGER PRIMARY KEY,email TEXT,received_at TEXT NOT NULL,status TEXT NOT NULL,extra_guests INTEGER)")
        db.executemany("INSERT INTO invites VALUES (?,?,?)",invites)
        db.executemany("INSERT INTO responses VALUES (?,?,?,?,?)",responses)
        db.execute("PRAGMA query_only=ON")
        if hasattr(db,"setlimit"):
            db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,1_000_000)
            db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,32_000)
        db.set_authorizer(reader)
        remaining=500
        def guard():
            nonlocal remaining
            remaining-=1
            return int(remaining<=0)
        db.set_progress_handler(guard,1000)
        cur=db.execute(query)
        columns=[col[0] for col in (cur.description or [])]
        # Any surplus over the number of invitations already proves a row mismatch.
        return columns,[list(r) for r in cur.fetchmany(len(invites)+2)]
    finally:
        db.close()


def export_examples(counter):
    return [list(row) for row in sorted(counter.elements(),key=repr)[:3]]


def evaluate(query,sheets):
    details=[]
    for name,invites,responses,expected in sheets:
        row={"sheet":name}
        try:
            cols,observed=execute(query,invites,responses)
            target=collections.Counter(map(tuple,expected))
            actual=collections.Counter(map(tuple,observed))
            row.update(columns_ok=cols==HEADERS,rows_ok=target==actual)
            if cols!=HEADERS:
                row["returned_columns"]=cols
            if target!=actual:
                row.update(missing_examples=export_examples(target-actual),
                           unexpected_examples=export_examples(actual-target))
        except sqlite3.Error as error:
            row.update(columns_ok=False,rows_ok=False,execution_error=str(error))
        details.append(row)
    return details


def evaluate_batch(batch,mode):
    sheets=list(test_sheets())
    info=[]
    spec=json.loads((HERE/(batch+".json")).read_text(encoding="utf-8"))
    files=sorted((HERE/"runs"/batch).glob("*/result.json"))
    if len(files)!=len(spec["sequence"]):
        raise ValueError("Batch incomplete")
    for p in files:
        record=json.loads(p.read_text(encoding="utf-8"))
        row={"run":p.parent.name,"status":record["status"]}
        if record["status"]=="completed":
            raw=p.with_name("response.txt").read_bytes()
            query,plain=sql_text(raw.decode("utf-8"))
            checks=evaluate(query,sheets)
            row.update(reply_sha256=hashlib.sha256(raw).hexdigest(),plain_sql=plain,
                       sheets_passed=sum(c["columns_ok"] and c["rows_ok"] for c in checks),
                       sheets_checked=len(checks),checks=checks)
        info.append(row)
    out=HERE/"evaluations"/(batch+".json")
    if mode=="record":
        out.parent.mkdir(exist_ok=True)
        with out.open("x",encoding="utf-8",newline="\n") as f:
            json.dump({"sqlite_version":sqlite3.sqlite_version,"runs":info},f,indent=2)
            f.write("\n")
    else:
        recorded=json.loads(out.read_text(encoding="utf-8"))
        if recorded["runs"]!=info:
            raise ValueError("SQLite replay differs from the published observations")
    print(batch,[(r["run"],r.get("sheets_passed")) for r in info],flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode",choices=["record","verify"])
    ap.add_argument("--batch",default="pilot")
    args=ap.parse_args()
    evaluate_batch(args.batch,args.mode)
