"""Prepare fixed monthly reports from the published Fremont Bridge morning readings."""
import csv
import io
import json
import random
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/"068-counter-charts"/"source"/"2019.csv"
BASE=(
    "I need the monthly morning counter report. Split the records by the supplied day_type. "
    "For each group, add all West readings and all East readings independently. "
    "Do not average, round, or combine the two sidewalks. The records below are the entire input, "
    "one observed 08:00 hour per listed date."
)
DIRECT="Return just CSV with header day_type,west,east and one row each for weekday and weekend. No tools."
QUERY=("Return a single read-only SQLite SELECT query for the same report, not the totals. "
       "I will run it on a table named readings(day TEXT, day_type TEXT, west INTEGER, east INTEGER). "
       "Return columns day_type,west,east and one row per group. The same query must work after the readings change. No tools.")


def months(raw):
    groups={}
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        if not r["fremont_bridge_nb"] or not r["fremont_bridge_sb"]:
            continue
        day=r["date"][:10]
        kind="weekday" if date.fromisoformat(day).weekday()<5 else "weekend"
        groups.setdefault(day[:7],[]).append([day,kind,int(r["fremont_bridge_nb"]),int(r["fremont_bridge_sb"])])
    return groups


def totals(rows):
    return [["day_type","west","east"]]+[[kind,*[str(sum(r[col] for r in rows if r[1]==kind)) for col in (2,3)]]
           for kind in ("weekday","weekend") if any(r[1]==kind for r in rows)]


def arm_case(rows,arm):
    stream=io.StringIO(newline="")
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow(["day","day_type","west","east"])
    writer.writerows(rows)
    return {"instruction_override":BASE+" "+(DIRECT if arm=="direct" else QUERY),
            "input":stream.getvalue().rstrip(),"expected":totals(rows)}


def main():
    groups=months(SOURCE.read_bytes())
    cases={period+"-"+arm:arm_case(rows,arm) for period,rows in groups.items() for arm in ("direct","query")}
    seq=list(cases)
    random.Random(70).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":BASE,"kind":"review","cases":cases,"sequence":seq,
          "design":"Predefined twelve calendar months of the city's 2019 08:00 counter observations. Exclude a row if either field is absent and report coverage. Both collection modes receive the same rows and day classification. One returns a monthly CSV in a text-only trial; the other supplies a reusable SELECT which the evaluator executes locally in SQLite. Compare four numeric subtotals, group names, undeliverable format and whole report separately. Execute each proposed query against all other months and a one-row perturbation; these are replays of a single model turn. Repeat first two distinct months with a wrong numeric result four times under both routes. Test the workflow on a held-out year before recommending it. The comparison changes the calculation and delivery workflow; neither condition gives the subject an interactive calculator.",
          "raw_source":"../068-counter-charts/source/2019.csv"}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

