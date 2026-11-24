"""Replay stored calendar agendas; optionally expand every actual reply in both libraries."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from prepare import FORMAT, SERIES, STUDY, fixture, plan, read, save


def clean(raw):
    text = raw.decode("utf8").strip()
    fenced = re.fullmatch(r"```[^\n]*\n(.*?)\n```", text, flags=re.S)
    return fenced.group(1).strip() if fenced else text, fenced is None


def python_expand(text):
    from icalendar import Calendar
    import recurring_ical_events
    try:
        cal = Calendar.from_ical(text)
        if cal.name != "VCALENDAR":
            raise ValueError("Expected one VCALENDAR")
        events = recurring_ical_events.of(cal).between(datetime(2025,1,1,tzinfo=timezone.utc),
                                                       datetime(2026,1,1,tzinfo=timezone.utc))
        rows = []
        for event in events:
            if str(event.get("STATUS","")).upper() == "CANCELLED":
                continue
            start, end = event.decoded("DTSTART"), event.decoded("DTEND")
            if start.tzinfo is None or end.tzinfo is None:
                raise ValueError("Appointment has no time zone")
            rows.append([str(event["UID"]),str(event["SUMMARY"]),start.astimezone(timezone.utc).strftime(FORMAT),
                         end.astimezone(timezone.utc).strftime(FORMAT),str(event.get("LOCATION",""))])
        return {"rows": sorted(rows)}
    except Exception as error:
        return {"error": type(error).__name__ + ": " + str(error)}


def obtain(runtime, texts):
    sys.path.insert(0, str(runtime))
    result = subprocess.run(["node",str(STUDY / "expand.cjs"),str(runtime)],input=json.dumps(texts).encode(),
                            capture_output=True,check=True)
    js = json.loads(result.stdout)
    for data in js.values():
        if "rows" in data:
            data["rows"].sort()
    return {k:{"python":python_expand(t),"javascript":js[k]} for k,t in texts.items()}


def retained_master(text, uid):
    unfolded = re.sub(r"\r?\n[ \t]", "", text).upper().splitlines()
    active = []
    for line in unfolded:
        if line == "BEGIN:VEVENT":
            active = []
        elif line == "END:VEVENT":
            if "UID:"+uid.upper() in active and any(v.startswith("RRULE:") for v in active) and not any(v.startswith("RECURRENCE-ID") for v in active):
                return True
        else:
            active.append(line)
    return False


def measure(observation, expect):
    if "error" in observation:
        return dict(readable=False, full_agenda=False, error=observation["error"])
    observed = Counter(map(tuple,observation["rows"]))
    wanted = Counter(map(tuple,expect["agenda"]))
    before = Counter(map(tuple,expect["before"]))
    old = tuple(expect["target"])
    to_add = wanted - before
    untouched = before - Counter({old:1})
    return dict(readable=True, full_agenda=observed==wanted,
                old_appointment_removed=old not in observed,
                requested_replacement_present=not bool(to_add-observed),
                untouched_appointments_present=not bool(untouched-observed),
                missing=sorted(map(list,(wanted-observed).elements())),
                extra=sorted(map(list,(observed-wanted).elements())))


def controls():
    data = {}
    expected = {}
    for topic in SERIES:
        original, _, _, before, _ = fixture(topic,"room-only")
        original_bytes = (STUDY / "calendars" / (topic+".ics")).read_bytes()
        assert original_bytes == original.replace("\n","\r\n").encode()
        lines = original.splitlines()
        anchor = next(x for x in lines if x.startswith("RECURRENCE-ID:"))
        moved = lines[[i for i,x in enumerate(lines) if x.startswith("DTSTART:")][1]].split(":",1)[1]
        data[topic+"-source"] = original
        data[topic+"-wrong-id"] = original.replace(anchor,"RECURRENCE-ID:"+moved)
        data[topic+"-lost-exclusion"] = "\n".join(x for x in lines if not x.startswith("EXDATE:"))
        for variant in ("source","wrong-id","lost-exclusion"):
            expected[topic+"-"+variant] = before
    return data, expected


def verify_batch(batch,runtime,write):
    pilot = read(STUDY / "pilot.json")
    assert pilot == plan()
    spec = read(STUDY / (batch+".json"))
    texts, before = controls()
    records = []
    for i, key in enumerate(spec["sequence"],1):
        run = f"{i:02}-{key}"
        directory = STUDY / "runs" / batch / run
        record = read(directory/"result.json")
        item = dict(run=run,case=key,status=record["status"])
        if record["status"] == "completed":
            raw = (directory/"response.txt").read_bytes()
            texts[run], item["plain_ics"] = clean(raw)
            item["response_sha256"] = hashlib.sha256(raw).hexdigest()
        else:
            assert record["status"] == "interrupted"
        records.append(item)

    dest = STUDY / "evaluations" / (batch+".json")
    replay = read(dest) if dest.exists() else None
    if runtime:
        observations = obtain(runtime,texts)
    else:
        assert replay, "Use --runtime to record the initial expansions"
        observations = dict(replay["controls"])
        observations.update({r["run"]:r["expanded"] for r in replay["runs"] if "expanded" in r})
    control_results = {k:observations[k] for k in before}
    for k,v in control_results.items():
        for reader,obs in v.items():
            assert "rows" in obs, (k,reader,obs)
            assert (obs["rows"] == before[k]) == k.endswith("-source"), (k,reader,obs)
    for item in records:
        if item["status"] != "completed":
            continue
        run = item["run"]
        expect = spec["cases"][item["case"]]["expected"]
        item["expanded"] = observations[run]
        item["checks"] = {k:measure(v,expect) for k,v in item["expanded"].items()}
        item["series_retained"] = retained_master(texts[run],expect["target"][0])
        item["reader_agreement"] = item["expanded"]["python"]==item["expanded"]["javascript"]
    report = {"controls":control_results,"runs":records}
    if write:
        assert runtime
        dest.parent.mkdir(exist_ok=True)
        save(dest,report)
    elif replay != report:
        raise ValueError("Recorded calendar results differ from replay")
    print(batch, Counter((r["case"].split("-")[-1],r["checks"]["python"]["full_agenda"],
                          r["checks"]["javascript"]["full_agenda"],r["series_retained"])
                         for r in records if r["status"]=="completed"))
    wrong_pairs = []
    for row in records:
        if row["status"]=="completed" and any(not x["full_agenda"] for x in row["checks"].values()):
            pair = row["case"].rsplit("-",1)[0]
            if pair not in wrong_pairs:
                wrong_pairs.append(pair)
    return wrong_pairs[:2]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime",type=Path,help="Directory containing installed Python readers and node_modules/ical.js")
    ap.add_argument("--write",action="store_true")
    args = ap.parse_args()
    pairs = verify_batch("pilot",args.runtime,args.write)
    if pairs:
        p = read(STUDY/"pilot.json")
        selection = [k for k in p["sequence"] if k.rsplit("-",1)[0] in pairs]
        repeat = dict(p,sequence=selection,cases={k:p["cases"][k] for k in selection})
        target = STUDY/"repeat.json"
        if args.write and not target.exists():
            save(target,repeat)
        else:
            assert read(target)==repeat
            verify_batch("repeat",args.runtime,args.write)
