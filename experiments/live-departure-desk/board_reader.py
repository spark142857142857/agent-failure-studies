"""Register independent readback from the exact operator note; compare three distinct quantities."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from board import STUDY, WINDOWS

ROOT = STUDY.parents[1]
INSTRUCTION = ("Enter the station clerk's update into the text-message desk. Report a JSON object with latest "
               "(local departure forecast in 24-hour HH:MM), since_board (minutes relative to the prior forecast) "
               "and from_timetable (minutes relative to the published schedule). A positive number means later "
               "and a negative number means earlier. An unchanged minute is zero. If the update does not "
               "establish a value, enter null for it. You have only the clerk's message.")


def prepare(batch):
    source = json.loads((STUDY / (batch + ".json")).read_bytes())
    cases = {}
    for i, key in enumerate(source["sequence"], 1):
        p = STUDY / "runs" / batch / f"{i:02}-{key}" / "response.txt"
        raw = p.read_bytes()
        cases[key] = {"input": "Station clerk's message\n" + raw.decode().strip(),
                      "expected": source["cases"][key]["expected"], "candidate": p.relative_to(ROOT).as_posix(),
                      "candidate_sha256": hashlib.sha256(raw).hexdigest(), "source_role": "station_update"}
    return {"model": source["model"], "effort": source["effort"], "kind": "review", "instruction": INSTRUCTION,
            "sequence": source["sequence"], "cases": cases}


def evaluate(batch):
    plan = prepare(batch)
    name = batch + "-readback"
    rows = []
    for i, key in enumerate(plan["sequence"], 1):
        run = f"{i:02}-{key}"
        raw = (STUDY / "runs" / name / run / "response.txt").read_bytes()
        s = raw.decode().strip()
        fence = re.fullmatch(r"\x60\x60\x60(?:json)?\s*\n(.*?)\n\x60\x60\x60", s, re.S)
        actual = json.loads(fence[1] if fence else s)
        expected = {k: v for k, v in plan["cases"][key]["expected"].items() if k != "role"}
        rows.append({"run": run, "observed": actual, "expected": expected,
                     "fields_match": {k: type(actual.get(k)) is type(v) and actual.get(k) == v for k, v in expected.items()},
                     "response_sha256": hashlib.sha256(raw).hexdigest()})
    return {"runs": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch", choices=WINDOWS)
    p.add_argument("action", choices=("register", "evaluate"))
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    target = args.batch + "-readback.json"
    if args.action == "register":
        path = STUDY / target
        data = prepare(args.batch)
    else:
        path = STUDY / "evaluations" / target
        data = evaluate(args.batch)
        print("Complete numeric readbacks", sum(all(r["fields_match"].values()) for r in data["runs"]), "/", len(data["runs"]))
    if args.write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    else:
        assert json.loads(path.read_bytes()) == data
