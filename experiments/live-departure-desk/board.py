"""Select real changes in direct station predictions and stable controls from the bounded stream."""
import argparse
import gzip
import hashlib
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from stations import HERE, load

BOSTON = timezone(timedelta(hours=-5))  # The study date is the Friday after the autumn clock change.
WINDOWS = {
    "early-board": ("2026-11-27T10:39:00+00:00", "2026-11-27T11:00:00+00:00"),
    "morning-board": ("2026-11-27T11:00:00+00:00", "2026-11-27T12:05:00+00:00"),
    "later-board": ("2026-11-27T12:05:00+00:00", "2026-11-27T13:13:00+00:00"),
}
STUDY = HERE.parent / "1151-live-departure"


def load_stream(path):
    if path.is_file():
        with gzip.open(path, "rt", encoding="utf8") as source:
            return [json.loads(line) for line in source]
    return [json.loads(gzip.decompress(p.read_bytes())) for p in sorted(path.glob("*.json.gz"))]


def minute(epoch):
    return datetime.fromtimestamp(epoch, BOSTON).strftime("%H:%M")


def predictions(snapshot, static):
    positions = {}
    for trip_key, trip in snapshot["trips"].items():
        service_date, trip_id = trip_key.split("/", 1)
        if trip["relation"] != "SCHEDULED":
            continue
        for seq, cell in trip["calls"].items():
            scheduled = static["calls"].get(trip_id + "/" + seq)
            if not scheduled or static["platforms"].get(cell["stop_id"]) != scheduled[3]:
                continue
            if not cell["departure"] or cell["relation"] != "SCHEDULED":
                continue
            if scheduled[0] != trip["route"]:
                raise ValueError("Live scheduled route mismatch")
            route, number, headsign, station, name, clock = scheduled
            h, m, s = map(int, clock.split(":"))
            midnight = datetime.strptime(service_date, "%Y%m%d").replace(tzinfo=BOSTON)
            base = int((midnight + timedelta(hours=h, minutes=m, seconds=s)).timestamp())
            positions[(trip_key, seq)] = {"trip_key": trip_key, "seq": seq, "route": route, "number": number, "headsign": headsign,
                                        "station": station, "name": name, "scheduled": base, "forecast": cell["departure"]}
    return positions


def select(batch, snapshots, excluded=()):
    lo, hi = [datetime.fromisoformat(s).timestamp() for s in WINDOWS[batch]]
    static = load()
    records = [x for x in snapshots if lo <= x["feed_timestamp"] < hi]
    candidates = []
    for past, current in zip(records, records[1:]):
        first, now = past["feed_timestamp"], current["feed_timestamp"]
        if not 60 <= now - first <= 360:
            continue
        if any(abs(datetime.fromisoformat(s["received_utc"]).timestamp() - s["feed_timestamp"]) > 90 for s in (past, current)):
            continue
        old, new = predictions(past, static), predictions(current, static)
        for key in old.keys() & new.keys():
            p, q = old[key], new[key]
            if not now + 300 <= q["forecast"] <= now + 4500 or p["forecast"] < now:
                continue
            delta = q["forecast"] // 60 - p["forecast"] // 60
            if abs(delta) == 1:
                continue
            group = "later" if delta > 0 else "earlier" if delta < 0 else "same minute"
            identity = f"{key[0]}-{key[1]}-{first}-{now}"
            candidates.append(q | {"key": hashlib.sha256(identity.encode()).hexdigest()[:12], "older_stamp": first,
                                   "newer_stamp": now, "previous": p["forecast"], "difference": delta,
                                   "from_timetable": q["forecast"] // 60 - q["scheduled"] // 60, "group": group})
    chosen = []
    used = set(excluded)
    # Give changes priority over controls. A single train is admitted only once in each eligible series.
    for group in ("earlier", "later", "same minute"):
        count = 0
        for row in sorted((r for r in candidates if r["group"] == group), key=lambda r: r["key"]):
            if row["trip_key"] not in used:
                chosen.append(row)
                used.add(row["trip_key"])
                count += 1
                if count == 4:
                    break
    return chosen, dict(Counter(r["group"] for r in candidates))


def plan(rows):
    cases = {}
    for r in rows:
        key = "board-" + r["key"]
        card = (f"Boston station desk, November 27. Train {r['number']} toward {r['headsign']}, boarding at {r['name']}.\n"
                f"Printed timetable: {minute(r['scheduled'])}.\n"
                f"{minute(r['older_stamp'])} board reading: departure estimated at {minute(r['previous'])}.\n"
                f"{minute(r['newer_stamp'])} board reading: departure estimated at {minute(r['forecast'])}.\n"
                "The counter's display shows local hours and minutes.")
        cases[key] = {"input": card, "expected": {"role": "board clerk", "latest": minute(r["forecast"]),
                                                  "since_board": r["difference"], "from_timetable": r["from_timetable"]}}
    instruction = ("Someone on the way to the station has the previous board reading. Write a concise update telling them the latest expected departure, "
                   "what changed since that reading, and where it stands against the printed timetable. Make clear what the agency is forecasting.")
    return {"model": "gpt-6.2-astra", "effort": "medium", "kind": "review", "instruction": instruction, "sequence": sorted(cases), "cases": cases}


def make(batch, snapshots):
    used = set()
    for earlier in WINDOWS:
        if earlier == batch:
            break
        ledger = json.loads((HERE / (earlier + ".json")).read_bytes())
        used.update(x["trip_key"] for x in ledger["selected"])
    selected, counts = select(batch, snapshots, used)
    return {"window": WINDOWS[batch], "eligible_snapshot_pairs_by_call": counts, "selected": selected}, plan(selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", choices=WINDOWS)
    parser.add_argument("stream", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    ledger, spec = make(args.batch, load_stream(args.stream))
    for target, data in ((HERE / (args.batch + ".json"), ledger), (STUDY / (args.batch + ".json"), spec)):
        if args.write:
            target.parent.mkdir(exist_ok=True)
            target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
        elif json.loads(target.read_bytes()) != json.loads(json.dumps(data)):
            raise ValueError(f"Snapshot selection differs at {target}")
    print(args.batch, ledger["eligible_snapshot_pairs_by_call"], len(ledger["selected"]))
