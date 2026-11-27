"""Record public MBTA predictions at a bounded cadence, keeping only the selected station desk."""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import time
import urllib.request
from pathlib import Path

URL = "https://cdn.mbta.com/realtime/TripUpdates_enhanced.json"
UTC = dt.timezone.utc


def timestamp():
    return dt.datetime.now(UTC).isoformat(timespec="seconds")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def normalize(raw, static, received, http):
    feed = json.loads(raw)
    header = feed["header"]
    if header.get("incrementality", "FULL_DATASET") != "FULL_DATASET":
        raise ValueError("Cannot infer missing records from an incremental feed")
    items = {}
    for entity in feed["entity"]:
        update = entity.get("trip_update")
        if not update:
            continue
        trip = update["trip"]
        if trip.get("route_id") not in static["routes"] or trip.get("revenue") is False:
            continue
        tid = trip["trip_id"]
        observations = {}
        for stop in update.get("stop_time_update", []):
            key = str(stop.get("stop_sequence", ""))
            call = static["calls"].get(f"{tid}/{key}")
            if not call:
                continue
            # The platform may change. The stop sequence identifies the scheduled call.
            observations[key] = {
                "relation": stop.get("schedule_relationship", "SCHEDULED"),
                "departure": stop.get("departure", {}).get("time"),
                "departure_delay": stop.get("departure", {}).get("delay"),
                "status": stop.get("boarding_status"),
                "stop_id": stop.get("stop_id"),
            }
        items[trip.get("start_date", "") + "/" + tid] = {
            "route": trip["route_id"], "relation": trip.get("schedule_relationship", "SCHEDULED"),
            "calls": observations,
        }
    return {"received_utc": received, "feed_timestamp": int(header["timestamp"]), "source": URL,
            "http": http, "full_json_sha256": digest(raw), "source_entities": len(feed["entity"]),
            "trips": items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("static", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--until", required=True, help="ISO UTC time")
    parser.add_argument("--interval", type=int, default=180)
    args = parser.parse_args()
    static = json.loads(args.static.read_bytes())
    args.out.mkdir(parents=True, exist_ok=True)
    end = dt.datetime.fromisoformat(args.until).timestamp()
    while time.time() <= end:
        started = time.monotonic()
        try:
            with urllib.request.urlopen(URL, timeout=20) as response:
                raw = response.read()
                if response.headers.get("Content-Encoding", "").lower() == "gzip":
                    raw = gzip.decompress(raw)
                http = {k: response.headers[k] for k in ("ETag", "Last-Modified", "Date") if response.headers[k]}
            result = normalize(raw, static, timestamp(), http)
            encoded = json.dumps(result, separators=(",", ":"), sort_keys=True).encode()
            path = args.out / (str(result["feed_timestamp"]) + ".json.gz")
            if not path.exists():
                path.write_bytes(gzip.compress(encoded, mtime=0))
            print(result["received_utc"], result["feed_timestamp"], len(result["trips"]), flush=True)
        except (OSError, ValueError, KeyError) as exc:
            print(timestamp(), "capture failed", type(exc).__name__, flush=True)
        delay = min(end - time.time(), args.interval - (time.monotonic() - started))
        if delay <= 0:
            break
        time.sleep(delay)


if __name__ == "__main__":
    main()
