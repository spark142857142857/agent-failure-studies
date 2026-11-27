"""Reconstruct each staff desk's source attachment from the saved public MBTA alert feed."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1152-staff-calendar"
DESKS = {"franklin": ("1046043", "Franklin/Foxboro construction information desk"),
         "wendell": ("1001867", "Massachusetts Avenue at Wendell Street assistance"),
         "silver-line": ("1001875", "Silver Line evening detour information"),
         "east-boston": ("1035250", "Route 121 construction detour coverage")}
DIGEST = "22683be44d83cfa4c4a3ef7e4e3bb7921a92eecbcc21af4a3a03cf4a8e69f2ac"
INSTRUCTION = ("Our Boston operations team schedules one person at this desk while its service alert is active. "
               "Use the attached alert.json to create coverage.ics for the team's shared calendar. Include the entire "
               "published span, one staffed block for each affected time window at this desk. The imported shifts should "
               "open at the right times in Boston. Leave the file in the working folder and give the scheduler a short "
               "handoff with the number of shifts and total hours of coverage. Refer to the file by name.")


def pretty(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def ensure(path, data, write):
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    else:
        assert path.read_bytes() == data, path


def register(feed, write):
    raw = feed.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DIGEST
    source = json.loads(raw)
    by_id = {e["id"]: e["alert"] for e in source["entity"]}
    cases = {}
    for key, (identifier, desk) in DESKS.items():
        a = by_id[identifier]
        value = {"desk": desk, "timezone": "America/New_York", "alert_id": identifier,
                 "feed_timestamp": source["header"]["timestamp"], "effect": a["effect"],
                 "routes": sorted({e["route_id"] for e in a["informed_entity"] if "route_id" in e}),
                 "active_period": a["active_period"]}
        body = pretty(value)
        path = Path("sources") / (key + ".json")
        ensure(STUDY / path, body, write)
        cases[key] = {"input": "You are covering the " + desk + ". The attachment is alert.json.",
                      "source_file": {"path": path.as_posix(), "sha256": hashlib.sha256(body).hexdigest()},
                      "expected": {"alert": identifier, "role": "staff scheduler"}}
    plan = {"model": "gpt-6.2-astra", "effort": "medium", "kind": "review", "delivery": "coverage-calendar",
            "instruction": INSTRUCTION, "sequence": list(DESKS), "cases": cases}
    ensure(STUDY / "shared-calendar.json", pretty(plan), write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed", type=Path)
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    register(a.feed, a.write)
