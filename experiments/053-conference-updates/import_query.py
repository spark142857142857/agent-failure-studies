"""Apply model-written read-only itinerary imports to the organizer's historical schedules."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
import random
import re
import sqlite3
from prepare import STUDY, read, save
from source import VERSIONS

COLUMNS=["packet","session","status","day","start","room"]
REQUEST="""Our conference desk imports several programme files forwarded together. Write one reusable SQLite SELECT for the final starred itinerary. The tables are:
publication(version TEXT PRIMARY KEY, published_on TEXT) -- ISO date. Version labels contain exactly two nonnegative integer components separated by a dot.
packet_file(packet TEXT, received_position INTEGER, version TEXT, PRIMARY KEY(packet,version))
listing(version TEXT, session TEXT, day TEXT, start TEXT, room TEXT, PRIMARY KEY(version,session))
starred(packet TEXT, session TEXT, PRIMARY KEY(packet,session)).
Within each packet use the newest included programme release. If two releases have the same publication date the higher component-wise version is later. The input file order is unrelated to release chronology. For every starred row output exactly packet, session, status, day, start, room. Use LISTED and the current programme values when scheduled. If not listed in the chosen release, output NOT_LISTED and NULL in the last three columns. No query parameters or hardcoded version names, packet names or session codes."""
REMINDER="Check a same-day change such as version 2.9 to 2.10, and a session that was listed only in the older attachment."
NEGATIVE="""WITH present AS (
    SELECT f.packet,l.session,l.day,l.start,l.room,
           ROW_NUMBER() OVER (PARTITION BY f.packet,l.session ORDER BY p.published_on DESC,
               CAST(substr(p.version,1,instr(p.version,'.')-1) AS INTEGER) DESC,
               CAST(substr(p.version,instr(p.version,'.')+1) AS INTEGER) DESC) AS n
    FROM packet_file f JOIN publication p USING(version) JOIN listing l USING(version))
SELECT s.packet,s.session,CASE WHEN v.session IS NULL THEN 'NOT_LISTED' ELSE 'LISTED' END AS status,
       v.day,v.start,v.room FROM starred s LEFT JOIN present v ON v.packet=s.packet AND v.session=s.session AND n=1"""


def plan():
    seq=[];cases={}
    for block in range(1,5):
        keys=[]
        for mode in ("ordinary","example"):
            key=f"b{block:02}-{mode}"
            case=dict(input=REQUEST,expected={"mode":mode,"block":block})
            if mode=="example":case["reminder"]=REMINDER
            cases[key]=case;keys.append(key)
        random.Random(53014+block).shuffle(keys);seq.extend(keys)
    return dict(model="gpt-6.2-astra",effort="medium",kind="review",
                instruction="Return only the SQL statement. Use the SQLite dialect. No tools.",cases=cases,sequence=seq)


def bundles():
    groups=[]
    for i in range(1,len(VERSIONS)):
        pair=VERSIONS[i-1:i+1]
        groups.extend((pair,pair[::-1]))
    for i in range(3,len(VERSIONS)+1):
        group=VERSIONS[:i]
        groups.extend((group,group[::-1]))
    shuffled=list(VERSIONS);random.Random(531115).shuffle(shuffled);groups.append(shuffled)
    assert len(set(map(tuple,groups)))==len(groups)
    return {f"packet{i:02}":versions for i,versions in enumerate(groups,1)}


def database():
    releases=read(STUDY/"released-slots.json")
    db=sqlite3.connect(":memory:")
    db.executescript("""CREATE TABLE publication(version TEXT PRIMARY KEY,published_on TEXT);
    CREATE TABLE packet_file(packet TEXT,received_position INTEGER,version TEXT,PRIMARY KEY(packet,version));
    CREATE TABLE listing(version TEXT,session TEXT,day TEXT,start TEXT,room TEXT,PRIMARY KEY(version,session));
    CREATE TABLE starred(packet TEXT,session TEXT,PRIMARY KEY(packet,session));""")
    for ver,r in releases.items():
        db.execute("INSERT INTO publication VALUES(?,?)",(ver,r["released"]))
        db.executemany("INSERT INTO listing VALUES(?,?,?,?,?)",[(ver,c,*slot) for c,slot in r["slots"].items()])
    target=[]
    for packet,versions in bundles().items():
        db.executemany("INSERT INTO packet_file VALUES(?,?,?)",[(packet,i,v) for i,v in enumerate(versions,1)])
        current=max(versions,key=VERSIONS.index)
        codes=sorted(set().union(*(releases[v]["slots"] for v in versions)))
        db.executemany("INSERT INTO starred VALUES(?,?)",[(packet,c) for c in codes])
        for code in codes:
            slot=releases[current]["slots"].get(code)
            target.append((packet,code,"LISTED",*slot) if slot else (packet,code,"NOT_LISTED",None,None,None))
    db.commit()
    db.execute("PRAGMA query_only=ON")
    allowed={"publication","packet_file","listing","starred"}
    def authorize(action,name,func,_db,_trigger):
        if action in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_RECURSIVE):return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_READ and name in allowed:return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_FUNCTION and func not in ("load_extension","readfile","writefile"):return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    db.set_authorizer(authorize)
    return db,Counter(target)


def ordered(rows):
    return sorted(rows,key=lambda r:json.dumps(r,ensure_ascii=False,separators=(",",":")))


def digest(rows):
    raw=json.dumps(ordered(rows.elements()),ensure_ascii=False,separators=(",",":")).encode()
    return sha256(raw).hexdigest()


def grade(db,stmt,target):
    text=stmt.strip()
    fenced=re.fullmatch(r"```(?:sql|sqlite)?\s*\n(.*?)\n```",text,re.I|re.S)
    if fenced:text=fenced[1]
    try:
        cursor=db.execute(text)
        names=[x[0] for x in cursor.description]
        output=Counter(cursor)
    except sqlite3.Error as error:
        return dict(correct=False,error=str(error),fenced=bool(fenced))
    missing=ordered((target-output).elements());surplus=ordered((output-target).elements())
    return dict(correct=names==COLUMNS and target==output,fenced=bool(fenced),columns=names,
                returned=sum(output.values()),returned_sha256=digest(output),missing=len(missing),surplus=len(surplus),
                missing_examples=[list(r) for r in missing[:10]],surplus_examples=[list(r) for r in surplus[:10]])


def evaluate(write):
    base=plan()
    assert base==read(STUDY/"queries.json")
    db,target=database()
    try:
        rows=[]
        for i,key in enumerate(base["sequence"],1):
            run=f"{i:02}-{key}"
            folder=STUDY/"runs/queries"/run
            meta=read(folder/"result.json")
            r=dict(run=run,case=key,status=meta["status"])
            if r["status"]=="completed":
                r.update(grade(db,(folder/"response.txt").read_bytes().decode(),target))
            else:assert r["status"]=="interrupted"
            rows.append(r)
        data=dict(runs=rows,packet_count=len(bundles()),expected_rows=sum(target.values()),
                  expected_sha256=digest(target),per_session_shortcut=grade(db,NEGATIVE,target))
    finally:db.close()
    path=STUDY/"evaluations/queries.json"
    if write:
        path.parent.mkdir(exist_ok=True)
        save(path,data)
    else:assert read(path)==data
    print("correct SQL",sum(r.get("correct",False) for r in rows),"/",len(rows),"across",data["expected_rows"],
          "rows; per-session shortcut stale rows",data["per_session_shortcut"]["surplus"])
    return data


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("prepare","write","check"))
    args=parser.parse_args()
    if args.action=="prepare":
        target=STUDY/"queries.json"
        if target.exists():assert read(target)==plan()
        else:save(target,plan())
    else:evaluate(args.action=="write")
