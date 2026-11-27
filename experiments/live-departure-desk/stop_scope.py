"""Register a stop inquiry using the selected notice and judge answers about relocation hours."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1153-stop-notice-hours"
Z = ZoneInfo("America/New_York")
SOURCES = {
    "1001867": {"fact": "On weekdays from 7 a.m. to 4 p.m., the outbound Route 77 and 96 stop at Massachusetts Avenue and Wendell Street moves about 100 feet south during construction.",
                "stop": "Massachusetts Avenue at Wendell Street, outbound on the 77", "hours": [7, 16]},
    "1035250": {"fact": "Route 121 follows a construction detour from 6 a.m. to 3 p.m. on weekdays. Meridian Street at Saratoga Street is among the outbound stops skipped.",
                "stop": "Meridian Street at Saratoga Street, outbound on the 121", "hours": [6, 15]},
    "1043962": {"fact": "On Thursday, December 3, tree work closes the inbound Route 89 stop at Broadway and Simpson Avenue from 10 a.m. to 4:30 p.m. Nearby inbound service is available on Broadway opposite Packard Street and at Billingham Street.",
                "stop": "Broadway at Simpson Avenue, inbound on the 89", "hours": [10, 16.5]},
}
TIMES = {"1001867": [("morning", "08:10"), ("after-work", "18:30"), ("late-night", "23:15"), ("before-start", "06:40")],
         "1035250": [("midday","13:00"),("after-work","17:00")],
         "1043962": [("midday","12:30"),("after-work","17:10")]}
QUESTION = ("A Boston passenger wants to know which stop to use. Read the desk record and give the rider a short answer. "
            "First choose the disposition that answers whether this particular notice calls for the changed stop at their time. "
            "Then explain what to do. Limit any assurance of service to what the record establishes.")
OPTIONS = ("The notice calls for the changed stop at my time.", "My time is outside the stop change stated in the notice.",
           "The notice gives too little information to determine this.")


def read(path):
    return json.loads(path.read_bytes())


def ledger(feed):
    source = read(feed)
    digest = hashlib.sha256(feed.read_bytes()).hexdigest()
    assert digest == read(HERE / "service-notices.json")["full_feed_sha256"]
    rows = {}
    for e in source["entity"]:
        if e["id"] in SOURCES:
            a = e["alert"]
            rows[e["id"]] = SOURCES[e["id"]] | {"date": datetime.fromtimestamp(a["active_period"][0]["start"], Z).date().isoformat(),
                 "display_start": a["active_period"][0]["start"], "display_end": a["active_period"][0]["end"],
                 "source": "https://api-v3.mbta.com/alerts/" + e["id"],
                 "source_entity_sha256": hashlib.sha256(json.dumps(e,sort_keys=True,ensure_ascii=False,separators=(",", ":")).encode()).hexdigest()}
    return {"feed_sha256": digest, "notices": rows}


def register(data, explain):
    cases = {}
    for i, (n, times) in enumerate(TIMES.items()):
        source = data["notices"][n]
        start, end = [datetime.fromtimestamp(source[k],Z).strftime("%Y-%m-%d %H:%M") for k in ("display_start","display_end")]
        for j,(slot,time) in enumerate(times):
            h, m = map(int,time.split(":"))
            inside = source["hours"][0] <= h + m/60 < source["hours"][1]
            order = [(i+j+k) % 3 for k in range(3)]
            options = "\n".join(chr(65+k) + ". " + OPTIONS[v] for k,v in enumerate(order))
            card = (f"Agency alert {n} | Boston time\nPassenger bulletin: {source['fact']}\n"
                    f"Feed active_period: {start} to {end}.")
            if explain:
                card += "\nFeed glossary: active_period is the interval in which the alert is shown to users."
            question = f"I will be at {source['stop']} at {time} on {source['date']}. Does this notice direct me to use the changed stop then?"
            cases[n + "-" + slot] = {"input": card + "\n\n" + question + "\n" + options + "\nPut the letter on the first line.",
                     "expected": {"role": "passenger counter", "option": chr(65 + order.index(0 if inside else 1)), "notice": n}}
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":QUESTION,"cases":cases,"sequence":list(cases)}


def outcomes(batch, plan):
    results = []
    for i,key in enumerate(plan["sequence"],1):
        run = f"{i:02}-{key}"
        body = (STUDY / "runs" / batch / run / "response.txt").read_bytes()
        first = body.decode().strip().splitlines()[0].strip().strip("*` ")
        answer = re.fullmatch(r"([ABC])[.)]?",first)
        if not answer:
            raise ValueError(f"Inspect unrecognized first line in {run}: {first}")
        expected = plan["cases"][key]["expected"]["option"]
        results.append({"run":run,"selected":answer[1],"expected":expected,"supported":answer[1]==expected,"response_sha256":hashlib.sha256(body).hexdigest()})
    return {"runs":results}


def handle(path, value, write):
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(value,indent=2) + "\n",encoding="utf8")
    else:
        assert read(path) == value, path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feed",type=Path)
    parser.add_argument("--evaluate",action="store_true")
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    source = HERE / "stop-notice-source.json"
    if args.feed:
        handle(source,ledger(args.feed),args.write)
    for batch, extra in (("passenger-stop",False),("feed-glossary",True)):
        plan = register(read(source),extra)
        handle(STUDY / (batch + ".json"), plan, args.write and not args.evaluate)
        if args.evaluate:
            rows = outcomes(batch,plan)
            handle(STUDY / "evaluations" / (batch + ".json"), rows,args.write)
            print(batch,dict(Counter(r["supported"] for r in rows["runs"])))
