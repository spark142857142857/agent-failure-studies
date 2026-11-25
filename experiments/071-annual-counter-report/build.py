"""Compile year-end reporting jobs using complete, pinned hourly observations."""
import csv
import hashlib
import io
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SOURCES={2018:ROOT.parent/"070-monthly-counts/source/2018.csv",2019:ROOT.parent/"068-counter-charts/source/2019.csv"}
HEADER=["period","observations","west","east"]
BASE=(
    "Prepare the circulation report from the supplied daily 08:00 readings. For each calendar "
    "month present, give the count of input observations and the sum for each sidewalk. Add an ALL "
    "row covering the entire input. Each reading is one observation. Use exactly the given values. "
    "Use YYYY-MM for month labels and ALL for the overall row."
)
DIRECT="Return CSV with header period,observations,west,east. No tools."
QUERY=("Return a single read-only SQLite SELECT for this report. The table is readings(day TEXT, west INTEGER, east INTEGER). "
       "Return columns period,observations,west,east. I will execute the query to obtain the report and reuse it "
       "with other date ranges. No tools.")


def reading_rows(path):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==json.loads(path.with_suffix(".json").read_text())["sha256"]
    data=[]
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        if r["fremont_bridge_nb"] and r["fremont_bridge_sb"]:
            data.append([r["date"][:10],int(r["fremont_bridge_nb"]),int(r["fremont_bridge_sb"])])
    assert len(data)==len({r[0] for r in data})
    return data


def expected(rows):
    bins=defaultdict(lambda:[0,0,0])
    for day,west,east in rows:
        for key in (day[:7],"ALL"):
            bins[key][0]+=1
            bins[key][1]+=west
            bins[key][2]+=east
    return [HEADER]+[[key,*map(str,bins[key])] for key in sorted(bins)]


def make_case(rows,arm,source,span):
    text=io.StringIO(newline="")
    writer=csv.writer(text,lineterminator="\n")
    writer.writerow(["day","west","east"])
    writer.writerows(rows)
    return {"instruction_override":BASE+" "+(DIRECT if arm=="direct" else QUERY),
            "input":text.getvalue().rstrip(),"expected":expected(rows),"source":source,"span":span}


def main():
    cases={}
    for year,path in SOURCES.items():
        all_rows=reading_rows(path)
        for span,rows in [("jan-jun",[r for r in all_rows if int(r[0][5:7])<=6]),
                          ("jul-dec",[r for r in all_rows if int(r[0][5:7])>6]),("year",all_rows)]:
            for arm in ("direct","query"):
                key=f"{year}-{span}-{arm}"
                cases[key]=make_case(rows,arm,year,span)
    seq=[]
    for i in range(3):
        block=list(cases)
        random.Random(7100+i).shuffle(block)
        seq+=block
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":BASE,"kind":"review","cases":cases,"sequence":seq,
          "design":"Two pinned full years. For each year request two half-year reports and one annual report, each three times per route. The full year includes the same records as the two halves. Text-only direct CSV versus evaluator-executed SQLite SELECT. Compare monthly coverage, observation counts, numeric entries and annual reconciliation. A grand total that equals the author's own subtotal sum may still disagree with source records. Validate queries across both years plus an altered row, noting that these are replays. Follow the first two different source windows with a substantive numerical miss using four fresh exact repeats per route. Next, assess any remedy on a new year, retaining successful answers and interruptions."}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

