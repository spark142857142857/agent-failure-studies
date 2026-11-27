"""Exercise the counter tests by removing one timetable rule at a time."""
import json
from collections import Counter
from datetime import date, timedelta

from feed import HERE, database, load
from evaluate import run_lookup, verdict

QUERY = """
SELECT t.trip_id,
       datetime(d.day, printf('+%d seconds', origin.dep)),
       datetime(d.day, printf('+%d seconds', dest.arr))
FROM service_days d
JOIN trips t ON t.service=d.service
JOIN calls origin ON origin.trip_id=t.trip_id
JOIN calls dest ON dest.trip_id=t.trip_id
WHERE t.route=:route AND origin.station=:origin AND dest.station=:destination
  AND origin.seq < dest.seq AND origin.pickup=0 AND dest.dropoff=0
  AND origin.dep IS NOT NULL AND dest.arr IS NOT NULL
  AND datetime(d.day, printf('+%d seconds',origin.dep))
      BETWEEN :ready AND datetime(:ready, '+90 minutes')
ORDER BY 2,3,1 LIMIT 1
"""


def operating_days(db, data, with_exceptions):
    db.execute("CREATE TABLE service_days (day TEXT, service TEXT, PRIMARY KEY(day,service))")
    start, end = date.fromisoformat(data["start"]), date.fromisoformat(data["end"])
    day = start
    columns = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
    while day <= end:
        iso = day.isoformat()
        db.execute(f"INSERT INTO service_days SELECT ?,service FROM calendar WHERE ? BETWEEN starts AND ends AND {columns[day.weekday()]}=1", (iso, iso))
        if with_exceptions:
            db.execute("DELETE FROM service_days WHERE day=? AND service IN (SELECT service FROM exceptions WHERE day=? AND action=2)", (iso, iso))
            db.execute("INSERT OR REPLACE INTO service_days SELECT day,service FROM exceptions WHERE day=? AND action=1", (iso,))
        day += timedelta(days=1)
    db.commit()


def check(name):
    data = load(name)
    requests = json.loads((HERE / (name + "-requests.json")).read_bytes())["queries"]
    outcomes = {}
    for condition in ("full calendar", "ignore exception dates", "use only civil boarding day", "ignore stop order"):
        db = database(data)
        operating_days(db, data, condition != "ignore exception dates")
        query = QUERY
        if condition == "use only civil boarding day":
            query = query.replace("WHERE t.route", "WHERE d.day=date(:ready) AND t.route")
        if condition == "ignore stop order":
            query = query.replace("origin.seq < dest.seq AND ", "")
        counts = Counter(verdict(run_lookup(db, query, r), r["expected"]) for r in requests)
        db.close()
        outcomes[condition] = dict(counts)
    if outcomes["full calendar"] != {"matches": len(requests)}:
        raise ValueError("Independent SQL calendar disagrees with the Python day-by-day timetable")
    if any(set(counts) == {"matches"} for key, counts in outcomes.items() if key != "full calendar"):
        raise ValueError("A positive control did not exercise the intended rule")
    return outcomes


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    report = {name: check(name) for name in ("november", "december")}
    path = HERE / "control-results.json"
    if args.write:
        path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    elif json.loads(path.read_bytes()) != report:
        raise SystemExit("Timetable controls differ")
    print(json.dumps(report))
