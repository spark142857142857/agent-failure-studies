"""Locate matched station-state intervals and compare the earlier forecasts inside each interval."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path
import re
from board import HERE, load, load_stream, predictions
from stream import ARCHIVE, normalized
from vehicles import SOURCE

VEHICLES = HERE / "vehicle-states.jsonl.gz"
OUTPUT = HERE / "vehicle-comparison.json"


def fresh_vehicle_states(snapshots):
    timeline = defaultdict(lambda: defaultdict(set))
    counts = Counter()
    stamps = [r["feed_timestamp"] for r in snapshots]
    assert stamps == sorted(set(stamps))
    for reading in snapshots:
        assert reading["source"] == SOURCE and re.fullmatch("[0-9a-f]{64}", reading["full_json_sha256"])
        received = datetime.fromisoformat(reading["received_utc"]).timestamp()
        for trip, token, seq, stop, status, observed in reading["rows"]:
            counts["recorded_rows"] += 1
            if not 0 <= received - observed <= 120:
                counts["stale_or_future_rows"] += 1
                continue
            timeline[(trip, token)][observed].add((seq, stop, status))
    counts["unique_vehicle_trips"] = len(timeline)
    return timeline, counts


def departures(timeline, static):
    calls = {}
    for (trip, token), by_time in timeline.items():
        times = sorted(by_time)
        for lo, hi in zip(times, times[1:]):
            if hi - lo > 150 or len(by_time[lo]) != 1 or len(by_time[hi]) != 1:
                continue
            earlier, = by_time[lo]
            later, = by_time[hi]
            seq, stop, state = earlier
            if state != "STOPPED_AT" or later[0] <= seq or later[2] not in ("IN_TRANSIT_TO", "INCOMING_AT", "STOPPED_AT"):
                continue
            _, trip_id = trip.split("/", 1)
            scheduled = static["calls"].get(trip_id + "/" + str(seq))
            if not scheduled or static["platforms"].get(stop) != scheduled[3]:
                continue
            key = (trip, str(seq))
            row = {"trip": trip, "vehicle_token": token, "seq": seq, "station": scheduled[4], "train": scheduled[1],
                   "standing_stamp": lo, "downstream_stamp": hi, "next_sequence": later[0], "next_status": later[2]}
            if key not in calls or (hi, lo) < (calls[key]["downstream_stamp"], calls[key]["standing_stamp"]):
                calls[key] = row
    return calls


def distance(value, lo, hi):
    return value - lo if value < lo else value - hi if value > hi else 0


def calculate(vehicle_rows, feeds):
    static = load()
    timeline, counts = fresh_vehicle_states(vehicle_rows)
    calls = departures(timeline, static)
    board_rows = [(r["feed_timestamp"], predictions(r, static)) for r in feeds
                  if abs(datetime.fromisoformat(r["received_utc"]).timestamp() - r["feed_timestamp"]) <= 90]
    for key, row in calls.items():
        lo, hi = row["standing_stamp"], row["downstream_stamp"]
        earlier = [(t, p[key]) for t, p in board_rows if 600 <= lo - t <= 1200 and key in p]
        if not earlier:
            row["earlier_board"] = None
            continue
        when, value = min(earlier, key=lambda entry: (abs((lo - entry[0]) - 900), entry[0]))
        row["earlier_board"] = {"feed_stamp": when, "forecast": value["forecast"], "scheduled": value["scheduled"],
                                "forecast_signed_distance_seconds": distance(value["forecast"], lo, hi),
                                "schedule_signed_distance_seconds": distance(value["scheduled"], lo, hi)}
    matched = [row for row in calls.values() if row["earlier_board"]]
    comparisons = {}
    for col in ("forecast", "schedule"):
        counts_by_side = Counter()
        for row in matched:
            seconds = row["earlier_board"][col + "_signed_distance_seconds"]
            counts_by_side["before" if seconds < 0 else "after" if seconds > 0 else "inside"] += 1
        comparisons[col] = dict(sorted(counts_by_side.items()))
    return {"snapshots": len(vehicle_rows), "first_receipt_utc": vehicle_rows[0]["received_utc"],
            "last_receipt_utc": vehicle_rows[-1]["received_utc"], "input_rows": dict(counts), "report_intervals": len(calls),
            "intervals_with_prior_forecast": len(matched), "intervals_without_prior_forecast": len(calls) - len(matched),
            "relation_to_report_interval": comparisons, "measurements": sorted(calls.values(), key=lambda r: (r["standing_stamp"], r["trip"], r["seq"])),
            "normalized_jsonl_sha256": hashlib.sha256(normalized(vehicle_rows)).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vehicles", type=Path, default=VEHICLES)
    parser.add_argument("--forecasts", type=Path, default=ARCHIVE)
    parser.add_argument("--pack", action="store_true")
    args = parser.parse_args()
    position_records = load_stream(args.vehicles)
    result = calculate(position_records, load_stream(args.forecasts))
    if args.pack:
        if not args.vehicles.is_dir():
            parser.error("Packing requires the source snapshot directory")
        VEHICLES.write_bytes(gzip.compress(normalized(position_records), mtime=0))
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    elif args.vehicles == VEHICLES and args.forecasts == ARCHIVE:
        assert result == json.loads(OUTPUT.read_bytes())
    print({k: v for k, v in result.items() if k not in ("measurements", "normalized_jsonl_sha256")})
