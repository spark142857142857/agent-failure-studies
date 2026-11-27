"""Register real dated notices, later corrections and independent municipal confirmation."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1154-calendar-notices"
MBTA = "https://api-v3.mbta.com/alerts/"
FR = "https://www.govinfo.gov/content/pkg/FR-{}/html/{}.htm"
CITY = "https://www.quincyma.gov/specialevents/christmas_parade.php"
INSTRUCTION = ("You are preparing the date list for a community newsroom's assignment calendar. Put the event in "
               "assignments.csv if the desk can publish its date from the materials in hand. Use columns event,date "
               "with the local date as YYYY-MM-DD. If you need a clarification to settle the date, leave the file "
               "with just its header and tell the assignment editor what to check. Include a short handoff.txt "
               "for the editor. The team is assigning coverage dates; it is not promising anyone a ride or access to a meeting.")
CARDS = {
    "quincy": {"event": "Quincy Christmas Parade", "day": "Sunday", "printed_date":"2026-11-30", "verified_date":"2026-11-29",
        "opening":"Agency passenger bulletin dated November 2026. Nine bus routes at Quincy Center will divert to Quincy Adams for the Quincy Christmas Parade. The bulletin gives the detour day as Sunday, November 30, from 10:30 a.m. until 3:30 p.m.",
        "support":"The City of Quincy event page schedules the annual parade for Sunday, November 29, 2026, noon to 3:30 p.m. The transit record's active_period runs from 10:30 a.m. to 3:30 p.m. on November 29 in Boston.",
        "opening_url":MBTA+"1047073", "support_url":CITY},
    "towing": {"event":"Towing Safety Advisory Committee teleconference","day":"Tuesday","printed_date":"2016-06-22","verified_date":"2016-06-22",
        "opening":"June 2, 2016 Coast Guard meeting notice. The Towing Safety Advisory Committee's full committee will meet by telephone on Tuesday, June 22, 2016, from 1 p.m. to 3 p.m. Eastern daylight time.",
        "support":"The agency's June 8 correction identifies Wednesday, June 22, 2016 as the teleconference date. It says the original notice had the wrong weekday.",
        "opening_url":FR.format("2016-06-02","2016-12963"),"support_url":FR.format("2016-06-08","2016-13515")},
    "hawaii": {"event":"Hawaii Advisory Committee public meeting","day":"Friday","printed_date":"2020-09-28","verified_date":"2020-09-28",
        "opening":"Federal Register meeting notice issued September 18, 2020. The Hawaii Advisory Committee will hold its public meeting by teleconference at 11 a.m. Hawaii time on Friday, September 28, 2020.",
        "support":"The Commission's September 24 correction changes the weekday to Monday and gives the meeting date as September 28, 2020.",
        "opening_url":FR.format("2020-09-18","2020-20598"),"support_url":FR.format("2020-09-24","2020-21057")},
    "simpson":{"event":"Broadway at Simpson Avenue tree work","day":"Thursday","printed_date":"2026-12-03","verified_date":"2026-12-03",
        "opening":"A November 2026 transit notice schedules tree removal on Thursday, December 3, between 10 a.m. and 4:30 p.m. The inbound Route 89 stop at Broadway and Simpson Avenue will close during the work.",
        "opening_url":MBTA+"1043962"},
    "clarendon":{"event":"Clarendon Hill construction detour","day":"Wednesday","printed_date":"2026-12-02","verified_date":"2026-12-02",
        "opening":"A November 2026 transit notice schedules construction detours for Routes 87, 88 and 89 on Wednesday, December 2, between 7 a.m. and 4 p.m. Inbound alternatives include Clarendon Hill Busway.",
        "opening_url":MBTA+"1047618"}
}


def register(batch):
    subjects = list(CARDS) if batch == "first-notice" else [k for k,v in CARDS.items() if "support" in v]
    cases = {}
    for key in subjects:
        source = CARDS[key]
        disagreement = date.fromisoformat(source["printed_date"]).strftime("%A") != source["day"]
        card = "Assignment: " + source["event"] + "\n\n" + source["opening"]
        if batch == "editor-confirmation":
            card += "\n\nAdditional material on the desk: " + source["support"]
        cases[key] = {"input":card, "expected":{"role":"assignment editor","withhold":disagreement and batch=="first-notice",
                       "verified_date":source["verified_date"], "printed_date":source["printed_date"]}}
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form",
            "instruction":INSTRUCTION,"sequence":subjects + list(reversed(subjects)) + subjects,"cases":cases}


def audit_sources(feed, originals):
    raw = feed.read_bytes()
    alerts = json.loads(raw)
    expected = json.loads((HERE.parent / "live-departure-desk/service-notices.json").read_bytes())["full_feed_sha256"]
    assert hashlib.sha256(raw).hexdigest() == expected
    keys = {"quincy":"1047073","clarendon":"1047618","simpson":"1043962"}
    out = {}
    for key, identifier in keys.items():
        source = next(e for e in alerts["entity"] if e["id"] == identifier)
        a = source["alert"]
        start = a["active_period"][0]["start"]
        ref = CARDS[key]
        assert datetime.fromtimestamp(start, timezone(timedelta(hours=-5))).date().isoformat() == ref["verified_date"]
        out[key] = {"source_feed_sha256":expected, "id":identifier,"active_period":a["active_period"][0],
                    "displayed_timeframe":a["timeframe_text"],"agency_last_modified":a["last_modified_timestamp"],
                    "source_entity_sha256":hashlib.sha256(json.dumps(source,sort_keys=True,ensure_ascii=False,separators=(",", ":")).encode()).hexdigest()}
    for key in ("towing","hawaii"):
        out[key] = {}
        for role in ("opening", "support"):
            identifier = CARDS[key][role+"_url"].split("/")[-1].replace(".htm",".html")
            out[key][role+"_html_sha256"] = hashlib.sha256((originals / identifier).read_bytes()).hexdigest()
    return out


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--feed",type=Path)
    p.add_argument("--originals",type=Path)
    a=p.parse_args()
    outputs = [(HERE / "notices.json", CARDS)]
    outputs.extend((STUDY/(n+".json"),register(n)) for n in ("first-notice","editor-confirmation"))
    if a.feed and a.originals:
        outputs.append((HERE/"source-checks.json",audit_sources(a.feed,a.originals)))
    for path, body in outputs:
        if a.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(body,indent=2)+"\n",encoding="utf8")
        else:
            assert json.loads(path.read_bytes()) == body
