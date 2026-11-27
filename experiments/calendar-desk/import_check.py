"""Compare real calendar imports against the published window union; retain exact output bytes."""
import argparse
from collections import Counter
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1152-staff-calendar"
ZONE = "America/New_York"
UTC = timezone.utc


def source_windows(source):
    # Union equivalent, including overlaps. A touching pair remains two distinct shifts.
    windows = []
    for lo, hi in sorted({(p["start"], p["end"]) for p in source["active_period"]}):
        assert hi > lo
        if windows and windows[-1][1] > lo:
            windows[-1] = (windows[-1][0], max(windows[-1][1], hi))
        else:
            windows.append((lo, hi))
    return windows


def collect_files(response):
    result = {}
    for file in json.loads(response)["files"]:
        name = file["path"]
        if name in result:
            raise ValueError("Duplicate submitted filename")
        result[name] = file["content"]
    return result


def output_for(folder, source, mode):
    files = collect_files((folder / "response.txt").read_bytes())
    if mode == "direct":
        return files["coverage.ics"], {"handoff": files.get("handoff.txt")}
    submitted = {"code": files["export.js"], "source": source, "runTime": int(datetime.fromisoformat(
        json.loads((folder / "result.json").read_bytes())["started_utc"]).timestamp() * 1000)}
    p = subprocess.run(["node", "--permission", "--disable-proto=throw", "--max-old-space-size=128",
                        str(HERE / "export.mjs")], input=json.dumps(submitted).encode(), capture_output=True,
                       env={**os.environ, "TZ": "UTC"}, timeout=10)
    if p.returncode:
        message = p.stderr.decode(errors="replace").splitlines()
        raise ValueError(next((s for s in message if re.match(r"^(Syntax|Type|Reference|Range|Eval)?Error:", s)),
                              "Export command did not return a calendar"))
    out = json.loads(p.stdout)
    return out["ics"], {"reported_shifts": out["shifts"], "reported_minutes": out["minutes"]}


def epoch(value):
    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime.combine(value, datetime.min.time())
    if value.tzinfo is None:
        value = value.replace(tzinfo=ZoneInfo(ZONE))
    return int(value.timestamp())


def native(body, bounds):
    from icalendar import Calendar
    import recurring_ical_events
    if any("FREQ=" + unit in body.upper() for unit in ("HOURLY", "MINUTELY", "SECONDLY")):
        raise ValueError("Subdaily recurrence outside the staffing calendar")
    calendar = Calendar.from_ical(body.encode())
    masters = calendar.walk("VEVENT")
    events = recurring_ical_events.of(calendar).between(*[datetime.fromtimestamp(x, UTC) for x in bounds])
    pairs = []
    for e in events:
        if str(e.get("STATUS", "")).upper() == "CANCELLED":
            continue
        pairs.append((epoch(e.start), epoch(e.end)))
    return sorted(pairs), len(masters)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def assess(actual, expected):
    left, right = Counter(actual), Counter(expected)
    def sample(diff):
        return [{"start": a, "end": b, "count": n} for (a, b), n in sorted(diff.items())[:4]]
    return {"imported_shifts": len(actual), "expected_shifts": len(expected),
            "imported_minutes": sum(b - a for a, b in actual) // 60,
            "expected_minutes": sum(b - a for a, b in expected) // 60,
            "missing": sum((right - left).values()), "extra": sum((left - right).values()),
            "duplicate_intervals": len(actual) - len(left), "missing_examples": sample(right-left),
            "extra_examples": sample(left-right), "expanded_sha256": digest(json.dumps(actual, separators=(",", ":")).encode())}


def calendar_cases(batch, mode):
    plan = json.loads((STUDY / (batch + ".json")).read_bytes())
    originals = json.loads((STUDY / "shared-calendar.json").read_bytes())
    for i, key in enumerate(plan["sequence"], 1):
        run = f"{i:02}-{key}"
        source_key = plan["cases"][key].get("source_key", key)
        source = json.loads((STUDY / originals["cases"][source_key]["source_file"]["path"]).read_bytes())
        folder = STUDY / "runs" / batch / run
        yield run, source, folder


def measure(batch, mode, write=False, library=None):
    target = STUDY / "evaluations" / (batch + ".json")
    rows = []
    for run, source, folder in calendar_cases(batch, mode):
        row = {"run": run, "alert": source["alert_id"]}
        expected = source_windows(source)
        bounds = [expected[0][0] - 8*86400, expected[-1][1] + 8*86400]
        try:
            body, note = output_for(folder, source, mode)
            row.update(note)
            data = body.encode("utf8")
            path = STUDY / "deliveries" / batch / run / "coverage.ics"
            if write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            elif path.read_bytes() != data:
                raise AssertionError("Delivered bytes changed")
            row["file_sha256"] = digest(data)
            actual, component_count = native(body, bounds)
            row["vevent_components"] = component_count
            row.update(assess(actual, expected))
            if library:
                command = ["node", str(HERE / "expand.mjs"), str(library), str(HERE / "boston-zone.ics"),
                           str(path), *map(str, bounds)]
                second = subprocess.run(command, capture_output=True, timeout=20, check=True)
                other = sorted(tuple(e) for e in json.loads(second.stdout))
                if other != actual:
                    raise AssertionError(f"Calendar implementations differ for {run}: {assess(other, expected)}")
        except (ValueError, KeyError, TypeError) as exc:
            row["error"] = type(exc).__name__ + ": " + str(exc)
        rows.append(row)
    result = {"runs": rows}
    if write:
        target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    else:
        assert json.loads(target.read_bytes()) == result, target
    for row in rows:
        print(row["run"], row.get("error", ""), "missing", row.get("missing"), "extra", row.get("extra"),
              "minutes", row.get("imported_minutes"), "/", row.get("expected_minutes"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch")
    p.add_argument("mode", choices=("direct","command"))
    p.add_argument("--write", action="store_true")
    p.add_argument("--second-reader", type=Path)
    args = p.parse_args()
    measure(args.batch, args.mode, args.write, args.second_reader)
