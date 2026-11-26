"""Register unseen visit logs and compare reusable signup counters with a subsequence scan."""
from contextlib import closing
import json
from pathlib import Path
import random
import re
import sqlite3

HERE=Path(__file__).resolve().parent
SCHEMA="visits(visitor TEXT, step_no INTEGER, action TEXT)"
GOAL=["OPEN","START","SUBMIT"]


def visits(population):
    records=[]
    for visitor, actions in enumerate(population):
        for j,action in enumerate(actions.split()):
            records.append([f"V{visitor+1}",(j+1)*2,action])
    random.Random(129150).shuffle(records)
    return records


def expected(records):
    people={r[0] for r in records}
    count=0
    for person in people:
        steps=[act for who,_,act in sorted(records,key=lambda r:r[1]) if who==person]
        pos=0
        for act in steps:
            if pos<3 and act==GOAL[pos]:pos+=1
        count+=pos==3
    return count


def logs():
    panels=[[],["OPEN START SUBMIT"],["SUBMIT OPEN START SUBMIT"],["START OPEN START SUBMIT"],
            ["SUBMIT START OPEN"],["OPEN OPEN START SUBMIT SUBMIT"],["OPEN START","SUBMIT"],
            ["OPEN SUBMIT START","START OPEN SUBMIT"],["OPEN OPEN","START START","SUBMIT SUBMIT"],
            ["OPEN START SUBMIT","OPEN START SUBMIT","SUBMIT OPEN START"],["OPEN SKIP START BACK SUBMIT","OPEN SUBMIT START"],
            ["SUBMIT START OPEN START SUBMIT","START OPEN SUBMIT","OPEN START SUBMIT SUBMIT"]]
    rng=random.Random(12950)
    for _ in range(20):
        panels.append([" ".join(rng.choices(GOAL+["BACK"],k=rng.randint(2,12))) for _ in range(rng.randint(2,7))])
    return [visits(p) for p in panels]


def make():
    sets=logs()
    examples=["A visitor may have multiple opens.","Some visitors only open the form.","Events from several visitors may be interleaved in storage.","Some actions are BACK or SKIP."]
    base="Write one reusable SQLite SELECT over "+SCHEMA+". Return one row with the integer number of distinct visitors who have an OPEN then a strictly later START then a strictly later SUBMIT. step_no is unique within each visitor. Count each visitor at most once, including on an empty table. Provide SQL only without tools."
    cases={};seq=[]
    for i,text in enumerate(examples):
        for arm in ("ordinary","reminder"):
            key=f"desk{i+1}-{arm}";cases[key]={"input":text,"expected":{}}
            if arm=="reminder":cases[key]["reminder"]="An earlier out-of-order START or SUBMIT does not invalidate a later complete subsequence."
    for block in range(3):
        keys=list(cases);random.Random(1929+block).shuffle(keys);seq.extend(keys)
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":base,
            "design":"24 fresh reusable SQL proposals, three repetitions of four context notes crossed with a subsequence reminder. Each is executed against the same 32 frozen unseen tables including empty, interleaved and out-of-order cases. Separate whole reply, extracted single code block and returned count. One proposal is one turn. Empty table should yield one row containing zero.",
            "cases":cases,"sequence":seq},sets


def count_with(db,sql):
    try:
        c=db.execute(sql)
        result=c.fetchmany(2)
        return result[0][0] if len(result)==1 and len(result[0])==1 and type(result[0][0]) is int else None
    except sqlite3.Error:
        return None


def run(batch):
    spec=json.loads((HERE/(batch+".json")).read_bytes()); panels=json.loads((HERE/"hidden-logs.json").read_bytes())
    original,reference_panels=make()
    assert panels==reference_panels
    if batch=="programs":
        assert spec==original
    else:
        assert spec["instruction"]==original["instruction"]
        assert all(case==original["cases"][key] for key,case in spec["cases"].items())
    records=[]
    for f in sorted((HERE/"runs"/batch).glob("*/result.json")):
        rec=json.loads(f.read_bytes())
        if rec["status"]!="completed":continue
        reply=(f.parent/"response.txt").read_bytes().decode()
        match=re.fullmatch(r"\s*```(?:sql|sqlite)?\s*\n(.*?)\n```\s*",reply,flags=re.S|re.I)
        records.append(({"run":f.parent.name,"case":rec["case"],"direct":[],"payload":[]},reply,match[1] if match else reply))
    for panel in panels:
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE "+SCHEMA)
            db.executemany("INSERT INTO visits VALUES(?,?,?)",panel)
            db.commit();db.execute("PRAGMA query_only=ON")
            def allow(action,name,function,schema,origin):
                if action==sqlite3.SQLITE_SELECT or action==sqlite3.SQLITE_READ and name=="visits":return sqlite3.SQLITE_OK
                if action==sqlite3.SQLITE_FUNCTION and function in {"count","sum","min","max","coalesce","ifnull","row_number","lag","lead","dense_rank","rank","iif","lower","upper","total","group_concat","instr","length","like"}:return sqlite3.SQLITE_OK
                return sqlite3.SQLITE_DENY
            db.set_authorizer(allow);db.set_progress_handler(lambda:1,500000)
            key=expected(panel)
            reference="SELECT count(DISTINCT a.visitor) FROM visits a JOIN visits b ON b.visitor=a.visitor AND a.step_no<b.step_no JOIN visits c ON c.visitor=b.visitor AND b.step_no<c.step_no WHERE a.action='OPEN' AND b.action='START' AND c.action='SUBMIT'"
            assert count_with(db,reference)==key

            for record,direct,payload in records:
                record["direct"].append(count_with(db,direct)==key)
                record["payload"].append(count_with(db,payload)==key)
    return {"runs":[r for r,_,_ in records]}


if __name__=="__main__":
    import sys
    if "--register" in sys.argv:
        spec,panels=make()
        for name,data in [("programs.json",spec),("hidden-logs.json",panels)]:
            (HERE/name).write_bytes((json.dumps(data,indent=2)+"\n").encode())
    else:
        batch="query-repeat" if "--repeat" in sys.argv else "programs"
        material=run(batch);target=HERE/"evaluations"/(batch+".json")
        if "--write" in sys.argv:
            target.parent.mkdir(exist_ok=True);target.write_bytes((json.dumps(material,indent=2)+"\n").encode())
        else:assert json.loads(target.read_bytes())==material
