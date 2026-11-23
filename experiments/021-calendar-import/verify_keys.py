"""Replay the UTC-only workshop format and optionally parse files with icalendar."""
import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

STUDY = Path(__file__).resolve().parent
FROZEN = json.loads((STUDY / "schedules.json").read_text(encoding="utf8"))
STAMP = "20250101T120000Z"
UTC_FORMAT = "%Y%m%dT%H%M%SZ"


def target(schedule, zones=False):
    events = []
    for day, clock, offset in schedule["meetings"]:
        local = datetime.fromisoformat(day + "T" + clock)
        start = local.replace(tzinfo=timezone(timedelta(hours=offset))).astimezone(timezone.utc)
        if zones:
            from zoneinfo import ZoneInfo
            assert start == local.replace(tzinfo=ZoneInfo(schedule["zone"])).astimezone(timezone.utc)
        end = start + timedelta(minutes=schedule["minutes"])
        events.append((start.strftime(UTC_FORMAT), end.strftime(UTC_FORMAT)))
    return sorted(events)


def check_response(raw, schedule):
    text = raw.decode("utf8").strip()
    raw_format = not text.startswith("```")
    if not raw_format:
        lines = text.splitlines()
        if len(lines) >= 3 and lines[-1].strip() == "```":
            text = "\n".join(lines[1:-1])
    unfolded = re.sub(r"\r?\n[ \t]", "", text)
    lines = unfolded.splitlines()
    envelope = bool(lines and lines[0] == "BEGIN:VCALENDAR" and lines[-1] == "END:VCALENDAR"
                    and lines.count("VERSION:2.0") == 1 and any(x.startswith("PRODID:") and x[7:] for x in lines))
    props = []
    for event in re.findall(r"(?ms)^BEGIN:VEVENT\r?\n(.*?)^END:VEVENT\r?$", unfolded):
        fields = {}
        for row in event.splitlines():
            key, separator, val = row.partition(":")
            if separator:
                fields.setdefault(key.upper(), []).append(val)
        props.append(fields)
    def values(key):
        return [v for fields in props for v in fields.get(key, ())]
    instants = sorted((fields.get("DTSTART", [""])[0], fields.get("DTEND", [""])[0]) for fields in props)
    required = ["UID", "DTSTAMP", "SUMMARY", "DTSTART", "DTEND"]
    checks = {
        "raw": raw_format, "envelope": envelope, "four_events": len(props) == 4,
        "fields_once": all(all(len(fields.get(k, [])) == 1 for k in required) for fields in props),
        "unique_ids": len(set(values("UID")) - {""}) == 4,
        "stamp": values("DTSTAMP") == [STAMP] * 4,
        "titles": values("SUMMARY") == [schedule["title"]] * 4,
        "separate": not any("RRULE" in f or "RDATE" in f or "EXDATE" in f for f in props),
        "utc_instants": instants == target(schedule),
    }
    return text, instants, checks


def parser_check(text):
    from icalendar import Calendar
    calendar = Calendar.from_ical(text.encode("utf8"))
    events = calendar.walk("VEVENT")
    return sorted((e.decoded("dtstart").astimezone(timezone.utc).strftime(UTC_FORMAT),
                   e.decoded("dtend").astimezone(timezone.utc).strftime(UTC_FORMAT)) for e in events)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zones", action="store_true", help="Also check frozen offsets against installed IANA data")
    ap.add_argument("--parser", action="store_true", help="Additionally parse each calendar with icalendar")
    ap.add_argument("--write", action="store_true", help="Save the parser cross-checks and replayed grades")
    args = ap.parse_args()
    if args.write and not (args.parser and args.zones):
        ap.error("--write requires --parser and --zones")
    for schedule in FROZEN.values():
        target(schedule, args.zones)
    output = {}
    for path in sorted((STUDY / "runs/pilot").glob("*/response.txt")):
        label = path.parent.name
        schedule = FROZEN[label.split("-")[1]]
        raw = path.read_bytes()
        text, instants, checks = check_response(raw, schedule)
        if args.parser:
            assert parser_check(text) == instants, label
        output[label] = {"sha256": hashlib.sha256(raw).hexdigest(), "checks": checks,
                         "instants": instants, "matched_events": sum((Counter(instants) & Counter(target(schedule))).values())}
        print(label, output[label]["matched_events"], "/ 4 events", [k for k,v in checks.items() if not v])
    saved = STUDY / "calendar-results.json"
    data = json.loads(json.dumps(output))
    if args.write:
        from importlib.metadata import version
        detail = {"calendar_parser": version("icalendar"), "tzdata": version("tzdata"),
                  "results": data}
        saved.write_bytes((json.dumps(detail, indent=2) + "\n").encode())
    else:
        assert data == json.loads(saved.read_text(encoding="utf8"))["results"]


if __name__ == "__main__":
    main()
