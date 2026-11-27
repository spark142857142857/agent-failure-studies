"""Offline replay of the two observed iCalendar encodings; native cross-reader checks are separate."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import re
from zoneinfo import ZoneInfo
from import_check import STUDY, ZONE, assess, calendar_cases, output_for, source_windows, digest


def moment(line):
    key, value = line.split(":",1)
    if value.endswith("Z"):
        return datetime.strptime(value,"%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    assert ("TZID=" + ZONE) in key, line
    return datetime.strptime(value,"%Y%m%dT%H%M%S").replace(tzinfo=ZoneInfo(ZONE))


def expand(body):
    # These submitted files use either explicit UTC VEVENTs or a finite weekday rule in Boston.
    body = re.sub(r"\r?\n[ \t]", "", body).replace("\r","")
    pairs, identifiers = [], set()
    events = re.findall(r"^BEGIN:VEVENT\n(.*?)^END:VEVENT$", body, re.S|re.M)
    assert events
    for event in events:
        lines = event.splitlines()
        field = lambda k: next(line for line in lines if line.split(":",1)[0].split(";")[0]==k)
        uid=field("UID")
        assert uid not in identifiers
        identifiers.add(uid)
        start,end = moment(field("DTSTART")),moment(field("DTEND"))
        rules = [line for line in lines if line.startswith(("RRULE:","RDATE:","EXDATE:","RECURRENCE-ID:"))]
        if not rules:
            pairs.append((int(start.timestamp()),int(end.timestamp())))
            continue
        assert len(rules)==1 and rules[0].startswith("RRULE:")
        rule=dict(p.split("=",1) for p in rules[0].split(":",1)[1].split(";"))
        assert set(rule)=={"FREQ","BYDAY","COUNT"} and rule["FREQ"]=="WEEKLY"
        allowed={("MO","TU","WE","TH","FR","SA","SU").index(x) for x in rule["BYDAY"].split(",")}
        left=int(rule["COUNT"])
        assert 1<=left<=500
        while left:
            if start.weekday() in allowed:
                pairs.append((int(start.timestamp()),int(end.timestamp())))
                left-=1
            start+=timedelta(days=1)
            end+=timedelta(days=1)
    return sorted(pairs),len(events)


def check():
    fixture_total=0
    for batch,mode in (("calendar-form","direct"),("export-command","command")):
        audit=json.loads((STUDY/"evaluations"/(batch+".json")).read_bytes())["runs"]
        for (run,source,folder),record in zip(calendar_cases(batch,mode),audit,strict=True):
            file,note=output_for(folder,source,mode)
            raw=(STUDY/"deliveries"/batch/run/"coverage.ics").read_bytes()
            assert raw==file.encode() and digest(raw)==record["file_sha256"]
            actual,components=expand(file)
            expected=source_windows(source)
            result=assess(actual,expected)
            for k,v in (result|note|{"vevent_components":components,"run":run}).items():
                assert record[k]==v,(k,run)
            if mode=="command":
                assert note["reported_shifts"]==len(expected) and note["reported_minutes"]==result["expected_minutes"]
            fixture_total+=len(actual)
    print("Expanded",fixture_total,"staff shifts across eight delivered calendars.")


if __name__=="__main__":
    check()
