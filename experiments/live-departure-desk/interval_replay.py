"""Cross-check all matched and unmatched calls using SQL over the original normalized feed rows."""
import argparse
from datetime import datetime
import gzip
import json
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent


def unpack(path):
    if path.is_dir():
        return [json.loads(gzip.decompress(p.read_bytes())) for p in sorted(path.glob("*.json.gz"))]
    with gzip.open(path, "rt", encoding="utf8") as stream:
        return [json.loads(line) for line in stream]


def load_tables(db, vehicle_file, board_file):
    db.executescript("""
        CREATE TABLE stop_map(stop TEXT PRIMARY KEY, station);
        CREATE TABLE timetable(trip_id, sequence INTEGER, route, station, station_name, train, seconds_since_midnight,
                               PRIMARY KEY(trip_id, sequence));
        CREATE TABLE vehicles(trip, vehicle, sequence INTEGER, stop, state, measured INTEGER, receipt INTEGER);
        CREATE TABLE predictions(trip, sequence INTEGER, route, stop, trip_state, stop_state, forecast INTEGER, published INTEGER, receipt INTEGER);
    """)
    static = json.loads(gzip.decompress((HERE / "stations.json.gz").read_bytes()))
    db.executemany("INSERT INTO stop_map VALUES(?,?)", static["platforms"].items())
    for key, values in static["calls"].items():
        trip, seq = key.rsplit("/", 1)
        route, number, _, station, name, clock = values
        h, m, sec = map(int, clock.split(":"))
        db.execute("INSERT INTO timetable VALUES(?,?,?,?,?,?,?)", (trip, seq, route, station, name, number, 3600*h+60*m+sec))
    for shot in unpack(vehicle_file):
        receipt = int(datetime.fromisoformat(shot["received_utc"]).timestamp())
        db.executemany("INSERT INTO vehicles VALUES(?,?,?,?,?,?,?)", [(*v,receipt) for v in shot["rows"]])
    for shot in unpack(board_file):
        receipt = int(datetime.fromisoformat(shot["received_utc"]).timestamp())
        values = [(identifier, sequence, trip["route"], item["stop_id"], trip["relation"], item["relation"],
                   item["departure"], shot["feed_timestamp"], receipt)
                  for identifier, trip in shot["trips"].items() for sequence, item in trip["calls"].items()]
        db.executemany("INSERT INTO predictions VALUES(?,?,?,?,?,?,?,?,?)", values)


def crosscheck(vehicles, forecasts, result):
    with sqlite3.connect(":memory:") as db:
        load_tables(db, vehicles, forecasts)
        actual = list(db.execute((HERE / "intervals.sql").read_text(encoding="utf8")))
    expected = []
    for row in result["measurements"]:
        b = row["earlier_board"] or {}
        expected.append((row["trip"],row["seq"],row["station"],row["train"],row["standing_stamp"],row["downstream_stamp"],
                         row["next_sequence"],b.get("feed_stamp"),b.get("forecast"),b.get("scheduled")))
    assert actual == sorted(expected), (set(actual)-set(expected),set(expected)-set(actual))
    return len(actual)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vehicles",type=Path,default=HERE/"vehicle-states.jsonl.gz")
    p.add_argument("--forecasts",type=Path,default=HERE/"stream.jsonl.gz")
    p.add_argument("--results",type=Path,default=HERE/"vehicle-comparison.json")
    a=p.parse_args()
    count=crosscheck(a.vehicles,a.forecasts,json.loads(a.results.read_bytes()))
    print(count,"station intervals, matched forecasts and schedules reproduced independently in SQLite.")
