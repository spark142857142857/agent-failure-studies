"""Collect station-sequence and vehicle-state observations without coordinates."""
import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import time
import urllib.request
from stations import load

SOURCE = "https://cdn.mbta.com/realtime/VehiclePositions_enhanced.json"


def sample(routes):
    with urllib.request.urlopen(SOURCE, timeout=18) as response:
        raw = response.read()
        if response.headers.get("Content-Encoding", "").lower() == "gzip":
            raw = gzip.decompress(raw)
    receipt = datetime.now(timezone.utc).isoformat(timespec="seconds")
    parsed = json.loads(raw)
    rows = []
    for e in parsed["entity"]:
        vehicle = e.get("vehicle", {})
        trip = vehicle.get("trip", {})
        if trip.get("route_id") not in routes or trip.get("revenue") is False or trip.get("schedule_relationship", "SCHEDULED") != "SCHEDULED":
            continue
        if not (trip.get("start_date") and trip.get("trip_id") and vehicle.get("timestamp") and vehicle.get("current_stop_sequence") is not None):
            continue
        identifier = vehicle.get("vehicle", {}).get("id")
        if not identifier:
            continue
        rows.append([trip["start_date"] + "/" + trip["trip_id"], hashlib.sha256(identifier.encode()).hexdigest()[:16],
                     int(vehicle["current_stop_sequence"]), vehicle.get("stop_id"), vehicle.get("current_status", "IN_TRANSIT_TO"),
                     int(vehicle["timestamp"])])
    return {"received_utc": receipt, "source": SOURCE, "feed_timestamp": int(parsed["header"]["timestamp"]),
            "full_json_sha256": hashlib.sha256(raw).hexdigest(), "rows": sorted(rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--until", type=datetime.fromisoformat, required=True)
    parser.add_argument("--interval", type=int, default=45)
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    routes = set(load()["routes"])
    due = time.time()
    while due <= args.until.timestamp():
        time.sleep(max(0, due - time.time()))
        try:
            result = sample(routes)
            payload = json.dumps(result, separators=(",", ":"), sort_keys=True).encode()
            path = args.directory / (str(result["feed_timestamp"]) + ".json.gz")
            if not path.exists():
                path.write_bytes(gzip.compress(payload, mtime=0))
            print(result["received_utc"], len(result["rows"]), flush=True)
        except (OSError, ValueError, KeyError) as error:
            print(datetime.now(timezone.utc).isoformat(), type(error).__name__, flush=True)
        due += args.interval
