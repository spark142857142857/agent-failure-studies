"""Reduce a frozen MBTA archive to direct ferries, preserving trip and stop IDs."""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from collections import defaultdict
from pathlib import Path

STUDY=Path(__file__).resolve().parent
SHA="4adc732ff63b2f37b81ecb77e5b4695d35f954a3ddd5f763ad954619c6ec73d4"
DAYS=("20241224","20241225","20241226")
def save(path, data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode())
def read(path):
    return json.loads(path.read_text(encoding="utf8"))
def load_source(archive):
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==SHA
    with zipfile.ZipFile(archive) as z:
        def table(n):
            with z.open(n+".txt") as raw:
                yield from csv.DictReader(io.TextIOWrapper(raw,encoding="utf-8-sig"))
        ferry={r["route_id"] for r in table("routes") if r["route_type"]=="4"}
        exceptions=[r for r in table("calendar_dates") if r["date"] in DAYS]
        possible={r["service_id"] for r in exceptions if r["exception_type"]=="1"}
        calendars={r["service_id"]:r for r in table("calendar")}
        possible.update(k for k,r in calendars.items() if r["start_date"]<=DAYS[-1] and r["end_date"]>=DAYS[0])
        trips={r["trip_id"]:[r["route_id"],r["service_id"]] for r in table("trips") if r["route_id"] in ferry and r["service_id"] in possible}
        used={t[1] for t in trips.values()}
        stops={r["stop_id"]:r["stop_name"] for r in table("stops")}
        visits=defaultdict(list)
        for r in table("stop_times"):
            if r["trip_id"] in trips:
                visits[r["trip_id"]].append([int(r["stop_sequence"]),r["stop_id"],r["arrival_time"],r["departure_time"],r["pickup_type"],r["drop_off_type"]])
        for tid in trips:
            trips[tid].append(sorted(visits[tid]))
        return dict(calendar={k:v for k,v in calendars.items() if k in used},
                    exceptions=[r for r in exceptions if r["service_id"] in used],trips=trips,
                    stops={k:v for k,v in stops.items() if any(x[1]==k for rows in visits.values() for x in rows)})

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    data=load_source(args.archive)
    path=STUDY/"ferry-source.json"
    if args.write: save(path,data)
    else: assert read(path)==data
