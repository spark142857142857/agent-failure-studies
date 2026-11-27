"""Reconstruct the selected published station calls and their platform-to-station mapping."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_SHA = "bda9e6a4396185410da3ae34268da1ea6b82433b57df676b6c131386a7ee66d3"
STATIONS = {"place-sstat", "place-north", "place-portr", "place-bbsta", "place-chels", "place-WML-0025",
            "place-ER-0168", "place-NHRML-0254", "place-rugg", "place-FR-0253", "place-NEC-1851", "place-WML-0214"}
ROUTES = {"CR-Fitchburg", "CR-Newburyport", "CR-Worcester", "CR-Providence", "CR-Lowell", "CR-Franklin"}


def rows(archive, name):
    with archive.open(name + ".txt") as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Different edition of the public schedule")
    with zipfile.ZipFile(path) as z:
        info = next(rows(z, "feed_info"))
        stops = {r["stop_id"]: r for r in rows(z, "stops")}
        trip = {r["trip_id"]: r for r in rows(z, "trips") if r["route_id"] in ROUTES}
        calls = {}
        for r in rows(z, "stop_times"):
            tid = r["trip_id"]
            stop = stops[r["stop_id"]]
            station = stop["parent_station"] or stop["stop_id"]
            if station in STATIONS and tid in trip and (r["pickup_type"] or "0") == "0":
                t = trip[tid]
                calls[f"{tid}/{int(r['stop_sequence'])}"] = [t["route_id"], t["trip_short_name"], t["trip_headsign"],
                                                          station, stops[station]["stop_name"], r["departure_time"]]
        platforms = {k: s["parent_station"] or k for k, s in stops.items() if (s["parent_station"] or k) in STATIONS}
    return {"source_url": "https://cdn.mbta.com/MBTA_GTFS.zip", "source_sha256": SOURCE_SHA,
            "feed_version": info["feed_version"], "start_date": info["feed_start_date"], "end_date": info["feed_end_date"],
            "routes": sorted(ROUTES), "stations": sorted(STATIONS), "calls": calls, "platforms": platforms}


def load():
    return json.loads(gzip.decompress((HERE / "stations.json.gz").read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = extract(args.archive)
    if args.write:
        raw = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        (HERE / "stations.json.gz").write_bytes(gzip.compress(raw, mtime=0))
    elif load() != result:
        raise SystemExit("Changed station desk")
    print(len(result["calls"]), "published station calls")
