"""Execute a restricted, data-only saved-report recipe against two table editions."""
import json
import math
import re
import sqlite3
from collections import Counter

AGGREGATES={"none":"","min":"MIN","max":"MAX","sum":"SUM","avg":"AVG","count":"COUNT"}
OPERATORS={"eq":"=","lt":"<","gt":">"}

def parse_number(value):
    if isinstance(value,bool):raise ValueError("Boolean is not a table number")
    text=str(value).strip()
    if re.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?",text):text=text.replace(",","")
    n=float(text)
    if not math.isfinite(n):raise ValueError("nonfinite")
    return n

def execute(recipe,table,rows):
    if set(recipe)!={"field","aggregate","where"}:raise ValueError("recipe keys")
    cols={f"c{i}":kind for i,kind in enumerate(table["types"])}
    field=recipe["field"];agg=AGGREGATES[recipe["aggregate"]]
    if field not in cols or not isinstance(recipe["where"],list):raise ValueError("field or filters")
    conditions=[];params=[]
    for col,op,value in recipe["where"]:
        if col not in cols or op not in OPERATORS or not isinstance(value,(int,float,str)):raise ValueError("invalid filter")
        conditions.append(f"{col} {OPERATORS[op]} ?")
        params.append(parse_number(value) if cols[col]=="real" else str(value))
    select=field if not agg else f"{agg}({field})"
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE records ("+", ".join(k+(" REAL" if v=="real" else " TEXT COLLATE NOCASE") for k,v in cols.items())+")")
        db.executemany("INSERT INTO records VALUES ("+",".join("?" for _ in cols)+")",rows)
        sql="SELECT "+select+" FROM records"+(" WHERE "+" AND ".join(conditions) if conditions else "")
        return [v[0] for v in db.execute(sql,params)]

def editions(table):
    rows=table["rows"]
    # A deterministic data update changes field associations without introducing
    # invalid column types. This checks a reusable recipe on a second local state.
    updated=[[rows[(r+i)%len(rows)][i] for i in range(len(table["types"]))] for r in range(len(rows))]
    return rows,updated+updated[:2]

def score(reply,expected):
    checks={"readable_recipe":False,"current_table":False,"updated_table":False}
    try:
        recipe=json.loads(reply)
        if not isinstance(recipe,dict):return checks
        for label,rows,key in zip(("current_table","updated_table"),editions(expected["table"]),expected["results"]):
            result=execute(recipe,expected["table"],rows)
            checks["readable_recipe"]=True
            def canon(values):return Counter(round(v,8) if isinstance(v,float) else v for v in values)
            checks[label]=canon(result)==canon(key)
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,sqlite3.Error):pass
    return checks
