"""Execute a proposed aggregate SELECT against one in-memory, read-only input table."""
import sqlite3
from contextlib import closing

SCHEMAS={
    3:"day TEXT, west INTEGER, east INTEGER",
    4:"day TEXT, day_type TEXT, west INTEGER, east INTEGER",
}
FUNCTIONS={"sum","total","round","coalesce","lower","upper","count","max","min","ifnull",
           "printf","substr","substring","strftime","date","trim","length","abs"}


def run_query(sql,rows):
    n=len(rows[0])
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE readings("+SCHEMAS[n]+")")
        db.executemany("INSERT INTO readings VALUES ("+",".join(["?"]*n)+")",rows)
        db.commit()
        db.execute("PRAGMA query_only = ON")
        def authorize(action,a,b,schema,origin):
            if action==sqlite3.SQLITE_SELECT or (action==sqlite3.SQLITE_READ and a=="readings"):
                return sqlite3.SQLITE_OK
            if action==sqlite3.SQLITE_FUNCTION and b.lower() in FUNCTIONS:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        db.set_authorizer(authorize)
        db.set_progress_handler(lambda:1,1000000)
        try:
            cursor=db.execute(sql)
            return [[c[0] for c in cursor.description]]+[list(r) for r in cursor.fetchmany(100)]
        except sqlite3.Error:
            return []
