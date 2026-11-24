"""Apply four release-selection rules to real conference attachments and reopen the attendee CSVs."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import closing
import csv
from pathlib import Path
import sqlite3
import tempfile
from prepare import HEADER, STUDY, read, result, save
from source import VERSIONS

ORDERING={"components":"major DESC, minor DESC","decimal":"CAST(version AS REAL) DESC",
          "text":"version COLLATE BINARY DESC","last_attachment":"ordinal DESC"}


def export(path,rows):
    with path.open("w",encoding="utf8",newline="") as handle:
        csv.writer(handle,lineterminator="\n").writerows(rows)
    with path.open(encoding="utf8",newline="") as handle:
        return list(csv.reader(handle))


def listing(db, version):
    sql="""SELECT w.code, CASE WHEN s.code IS NULL THEN 'NOT_LISTED' ELSE 'LISTED' END,
           coalesce(s.day,''),coalesce(s.clock,''),coalesce(s.room,'')
           FROM watch w LEFT JOIN slot s ON s.code=w.code AND s.version=?
           ORDER BY w.code"""
    return [HEADER,*map(list,db.execute(sql,(version,)))]


def compare(write):
    snapshots=read(STUDY/"released-slots.json")
    packets=read(STUDY/"packets.json")
    result_rows=[]
    examples={}
    with closing(sqlite3.connect(":memory:")) as db, tempfile.TemporaryDirectory(prefix="atlas-versioned-files-") as tmp:
        db.executescript("""
            CREATE TABLE publication(version TEXT PRIMARY KEY,major INTEGER,minor INTEGER);
            CREATE TABLE slot(version TEXT,code TEXT,day TEXT,clock TEXT,room TEXT,PRIMARY KEY(version,code));
            CREATE TABLE watch(code TEXT PRIMARY KEY);
            CREATE TABLE attachment(ordinal INTEGER,version TEXT);
        """)
        for v,snap in snapshots.items():
            db.execute("INSERT INTO publication VALUES(?,?,?)",(v,*map(int,v.split("."))))
            db.executemany("INSERT INTO slot VALUES(?,?,?,?,?)",[(v,c,*values) for c,values in snap["slots"].items()])
        path=Path(tmp)/"itinerary.csv"
        for old,new in zip(VERSIONS,VERSIONS[1:]):
            before,after=snapshots[old]["slots"],snapshots[new]["slots"]
            codes=sorted(set(before)|set(after))
            db.execute("DELETE FROM watch")
            db.executemany("INSERT INTO watch VALUES(?)",[(c,) for c in codes])
            target=result(codes,after)
            for view,ordered in (("earlier-first",(old,new)),("later-first",(new,old))):
                db.execute("DELETE FROM attachment")
                db.executemany("INSERT INTO attachment VALUES(?,?)",enumerate(ordered,1))
                for policy,sort in ORDERING.items():
                    sql="SELECT version FROM attachment JOIN publication USING(version) ORDER BY "+sort+" LIMIT 1"
                    selected=db.execute(sql).fetchone()[0]
                    rows=export(path,listing(db,selected))
                    wrong=[dict(code=a[0],saved=a[1:],expected=b[1:]) for a,b in zip(rows[1:],target[1:]) if a!=b]
                    assert [r[0] for r in rows]==[r[0] for r in target]
                    result_rows.append(dict(previous=old,current=new,view=view,policy=policy,
                                            selected=selected,compared=len(codes),wrong=wrong))
                    if new=="0.10" and view=="earlier-first" and policy in ("components","decimal"):
                        watch=next(p["keys"] for p in packets.values() if p["new"]==new)
                        subset=[rows[0],*[row for row in rows[1:] if row[0] in watch]]
                        examples[policy+"-itinerary.csv"]=subset
                        for ver in (old,new):
                            excerpt=[["session","date","start","room"]]
                            excerpt.extend([c,*snapshots[ver]["slots"][c]] for c in sorted(watch) if c in snapshots[ver]["slots"])
                            examples[ver+".csv"]=excerpt
        for filename,lines in examples.items():
            temp=Path(tmp)/filename
            export(temp,lines)
            dest=STUDY/"example"/filename
            if write:
                dest.parent.mkdir(exist_ok=True)
                dest.write_bytes(temp.read_bytes())
            else:assert dest.read_bytes()==temp.read_bytes()
    data={"comparisons":result_rows}
    dest=STUDY/"version-orders.json"
    if write:save(dest,data)
    else:assert read(dest)==data
    tally=Counter()
    for row in result_rows:tally[row["policy"],row["view"]]+=len(row["wrong"])
    print("incorrect attendee rows by policy and attachment order",dict(tally))
    return data


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__);ap.add_argument("--write",action="store_true")
    compare(ap.parse_args().write)
