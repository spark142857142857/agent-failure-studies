"""Query the reduced GTFS records independently, including both stop permissions."""
import sqlite3
from prepare import build
from source import STUDY,read

SQL = """
WITH service AS (
 SELECT c.id FROM calendar c WHERE c.start <= :day AND c.end >= :day
 AND substr(c.sun_to_sat,1+CAST(strftime('%w',:iso) AS INTEGER),1)='1'
 EXCEPT SELECT id FROM exceptions WHERE day=:day AND kind='2'
 UNION SELECT id FROM exceptions WHERE day=:day AND kind='1'
)
SELECT substr(o.depart,1,5),substr(d.arrive,1,5)
FROM visit o JOIN visit d ON o.trip=d.trip AND o.seq<d.seq
JOIN trip t ON t.id=o.trip JOIN service s ON s.id=t.service
WHERE o.stop=:origin AND d.stop=:destination AND o.pickup='0' AND d.dropoff='0'
AND CASE :kind WHEN 'depart' THEN substr(o.depart,1,5)>=:bound ELSE substr(d.arrive,1,5)<=:bound END
ORDER BY CASE :kind WHEN 'depart' THEN o.depart END ASC,
         CASE :kind WHEN 'arrive' THEN o.depart END DESC, d.arrive ASC LIMIT 1
"""
def main():
    data=read(STUDY/"ferry-source.json")
    plan,questions=build(data)
    assert plan==read(STUDY/"pilot.json") and questions==read(STUDY/"questions.json")
    db=sqlite3.connect(":memory:")
    db.executescript("""
    create table calendar (id,start,end,sun_to_sat);
    create table exceptions (id,day,kind);
    create table visit (trip,seq,stop,arrive,depart,pickup,dropoff);
    create table trip (id,service);""")
    weekdays="sunday monday tuesday wednesday thursday friday saturday".split()
    for ident,c in data["calendar"].items():
        db.execute("INSERT INTO calendar values(?,?,?,?)",(ident,c["start_date"],c["end_date"],"".join(c[x] for x in weekdays)))
    for r in data["exceptions"]:
        db.execute("INSERT INTO exceptions values(?,?,?)",[r["service_id"],r["date"],r["exception_type"]])
    for tid,(_,service,visits) in data["trips"].items():
        db.execute("INSERT INTO trip values(?,?)",(tid,service))
        db.executemany("INSERT INTO visit values(?,?,?,?,?,?,?)",[(tid,*r) for r in visits])
    for key,q in questions.items():
        day=q["date"]
        params=dict(q,day=day,iso=day[:4]+"-"+day[4:6]+"-"+day[6:])
        found=db.execute(SQL,params).fetchone() or ("NONE","NONE")
        assert list(found)==q["expected"],(key,found,q)
    print(len(questions),"distinct historical rider questions validated with SQL")

if __name__=="__main__":
    main()
    if (STUDY/"evaluations/pilot.json").exists():
        from score import main as audit
        audit("check")
