"""Build a small station timetable from the two dated MBTA archives used in this desk."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import sqlite3
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FEEDS = {
    "november": ("https://cdn.mbtace.com/archive/20241128.zip", "a034da05b7d71d9ce8977b9c59bee831cec52c4bf4a560ae3ad09e3064c27bcd"),
    "december": ("https://cdn.mbtace.com/archive/20241224.zip", "4adc732ff63b2f37b81ecb77e5b4695d35f954a3ddd5f763ad954619c6ec73d4"),
}
# Keep complete calls at these stations on each listed route, including the reverse direction.
ROUTES = {
    "CR-Fitchburg": ["place-north", "place-portr", "place-FR-0253", "place-FR-0301"],
    "CR-Newburyport": ["place-north", "place-chels", "place-ER-0168", "place-ER-0183", "place-GB-0198"],
    "CR-Worcester": ["place-sstat", "place-bbsta", "place-WML-0025", "place-WML-0214"],
    "CR-Providence": ["place-sstat", "place-rugg", "place-NEC-2173", "place-NEC-1851"],
    "Boat-F1": ["Boat-Hingham", "Boat-Long", "Boat-Hull", "Boat-Logan", "Boat-Rowes"],
}
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
SCHEMA = """
CREATE TABLE trips (trip_id TEXT PRIMARY KEY, route TEXT, service TEXT);
CREATE TABLE calls (trip_id TEXT, station TEXT, seq INTEGER, arr INTEGER, dep INTEGER, pickup INTEGER, dropoff INTEGER);
CREATE TABLE calendar (service TEXT PRIMARY KEY, starts TEXT, ends TEXT, mon INTEGER, tue INTEGER, wed INTEGER, thu INTEGER, fri INTEGER, sat INTEGER, sun INTEGER);
CREATE TABLE exceptions (service TEXT, day TEXT, action INTEGER, PRIMARY KEY (service,day));
CREATE INDEX calls_station ON calls(station,trip_id,seq);
CREATE INDEX calls_trip ON calls(trip_id,seq);
"""


def date_string(value):
    return f"{value[:4]}-{value[4:6]}-{value[6:8]}"


def seconds(value):
    if not value:
        return None
    h, m, s = map(int, value.split(":"))
    return h * 3600 + m * 60 + s


def records(archive, name):
    with archive.open(name + ".txt") as raw:
        yield from csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))


def extract(name, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != FEEDS[name][1]:
        raise ValueError("Archive digest differs from the registered MBTA source")
    with zipfile.ZipFile(path) as archive:
        info = next(records(archive, "feed_info"))
        stops = {r["stop_id"]: r for r in records(archive, "stops")}
        trips = {r["trip_id"]: (r["route_id"], r["service_id"]) for r in records(archive, "trips") if r["route_id"] in ROUTES}
        calls = []
        for r in records(archive, "stop_times"):
            trip = trips.get(r["trip_id"])
            if trip is None:
                continue
            stop = stops[r["stop_id"]]
            station = stop["parent_station"] or stop["stop_id"]
            if station not in ROUTES[trip[0]]:
                continue
            calls.append([r["trip_id"], station, int(r["stop_sequence"]), seconds(r["arrival_time"]), seconds(r["departure_time"]),
                          int(r["pickup_type"] or 0), int(r["drop_off_type"] or 0)])
        used = {r[0] for r in calls}
        services = {trips[k][1] for k in used}
        calendar = [[r["service_id"], date_string(r["start_date"]), date_string(r["end_date"]), *[int(r[d]) for d in DAYS]]
                    for r in records(archive, "calendar") if r["service_id"] in services]
        exceptions = [[r["service_id"], date_string(r["date"]), int(r["exception_type"])]
                      for r in records(archive, "calendar_dates") if r["service_id"] in services]
        return {"source": FEEDS[name][0], "archive_sha256": FEEDS[name][1], "version": info["feed_version"],
                "start": date_string(info["feed_start_date"]), "end": date_string(info["feed_end_date"]),
                "stations": {s: stops[s]["stop_name"] for values in ROUTES.values() for s in values},
                "trips": sorted([k, *trips[k]] for k in used), "calls": sorted(calls, key=lambda r: (r[0], r[2])),
                "calendar": sorted(calendar), "exceptions": sorted(exceptions)}


def encoded(data):
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()


def load(name):
    with gzip.open(HERE / (name + ".json.gz"), "rb") as f:
        return json.load(f)


def database(data):
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    for table in ("trips", "calls", "calendar", "exceptions"):
        rows = data[table]
        if rows:
            placeholders = ",".join("?" for _ in rows[0])
            db.executemany(f"INSERT INTO {table} VALUES ({placeholders})", rows)
    db.commit()
    return db


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=FEEDS)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = extract(args.name, args.archive)
    target = HERE / (args.name + ".json.gz")
    if args.write:
        target.write_bytes(gzip.compress(encoded(data), mtime=0))
    elif encoded(load(args.name)) != encoded(data):
        raise SystemExit("Normalized slice differs from the MBTA archive")
    print(args.name, data["version"], *(f"{n}={len(data[n])}" for n in ("trips", "calls", "calendar", "exceptions")))
