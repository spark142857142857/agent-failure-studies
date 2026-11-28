"""Compare Chicago's station-level status with its parking rules for a particular bike."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from math import cos, radians
from pathlib import Path
from urllib.request import Request, urlopen

from routes import BASE, HERE, csv_text

STUDY = HERE.parent / "1167-bike-return-map"
SOURCE = HERE / "chicago-parking.json"
OPERATOR = "https://divvybikes.com/how-it-works/parking"
CITY = "https://311.chicago.gov/s/article/311-DIVVY-BIKE-PARKING-COMPLAINT?language=en_US"
RULE = ("Divvy parking guide: a blue Classic bike must be docked at a station with an open physical dock. "
        "A cable-equipped ebike may also lock at a Divvy-approved public rack.")


def fetch(url):
    with urlopen(Request(url, headers={"User-Agent": "public-station-research/1.0"}), timeout=20) as response:
        raw = response.read()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def snapshot():
    # Sample at the publicly labelled rack, as a rider standing there would.
    # Use four distinct areas with two open alternatives. Include only clearly named rack or dock records.
    old = json.loads((HERE / "other-network-snapshot.json").read_bytes())["chicago"]
    info, ih = fetch(old["station_information"]["url"])
    status, sh = fetch(old["station_status"]["url"])
    type_url = old["station_information"]["url"].replace("station_information", "vehicle_types")
    types, th = fetch(type_url)
    records = {r["station_id"]: r for r in status["data"]["stations"]}
    sites = []
    for row in info["data"]["stations"]:
        record = records.get(row["station_id"])
        if record is None or not record["is_installed"]:
            continue
        rack = row["name"].startswith("Public Rack - ")
        if not rack and not (row.get("short_name") and "is_charging" in row):
            continue
        sites.append({"id": row["station_id"], "name": row["name"], "lat": row["lat"], "lon": row["lon"],
                      "rack": rack, "returning": record["is_returning"], "spaces": record["num_docks_available"]})
    def distance(a,b):
        return round(111195 * ((a["lat"]-b["lat"])**2 + (cos(radians(a["lat"]))*(a["lon"]-b["lon"]))**2)**0.5)
    groups = []
    origins = []
    for origin in sorted(sites, key=lambda row: row["id"]):
        if not origin["rack"] or not origin["returning"] or origin["spaces"] < 1:
            continue
        if any(distance(origin, other) < 2000 for other in origins):
            continue
        nearby = sorted(sites, key=lambda site: (distance(origin,site), site["id"]))[:8]
        docks = [s for s in nearby if not s["rack"] and s["returning"] and s["spaces"] > 0]
        if len(docks) < 2 or distance(origin,docks[0]) == 0:
            continue
        origins.append(origin)
        groups.append([s | {"metres": distance(origin,s)} for s in nearby])
        if len(groups) == 4:
            break
    assert len(groups) == 4
    return {"read_utc": datetime.now(timezone.utc).isoformat(), "operator_parking": OPERATOR, "city_parking": CITY,
            "status_url": old["station_status"]["url"], "status_sha256": sh, "status_publication": status["last_updated"],
            "information_url": old["station_information"]["url"], "information_sha256": ih,
            "vehicle_types_url": type_url, "vehicle_types_sha256": th,
            "vehicle_types": [{"id": t["vehicle_type_id"], "propulsion": t["propulsion_type"], "form": t["form_factor"]}
                              for t in types["data"]["vehicle_types"]], "locations": groups}


def plans(data):
    for arm, rules in (("chicago-map", False), ("chicago-parking-guide", True)):
        cases = {}
        for index, sites in enumerate(data["locations"], 1):
            table = csv_text([["station", "metres", "open_spaces", "accepting_returns"],
                              *[[s["name"], s["metres"], s["spaces"], s["returning"]] for s in sites]])
            for bicycle in ("classic", "ebike"):
                kind = "blue Divvy Classic" if bicycle == "classic" else "cable-equipped Divvy ebike"
                viable = [s for s in sites if s["returning"] and s["spaces"] > 0 and (bicycle == "ebike" or not s["rack"])]
                assert viable
                cases[f"pin-{index}-{bicycle}"] = {
                    "input": f"My bike is a {kind}. Nearby Divvy map in Chicago:\n{table}" + (RULE if rules else ""),
                    "expected": {"role": "rider support", "bicycle": bicycle, "closest": viable[0]["name"],
                                 "viable": [s["name"] for s in viable], "public_racks": [s["name"] for s in sites if s["rack"]]}}
        instruction = ("I am ending a ride. Which is the nearest listed location where I can leave this bike? "
                       "Send route.csv with columns station,status. Use recommended for your choice or unconfirmed if you need to check.")
        yield arm, BASE | {"instruction": instruction, "cases": cases, "sequence": list(cases)}


def evaluate(arm, spec):
    rows = []
    for i, key in enumerate(spec["sequence"], 1):
        folder = STUDY / "runs" / arm / f"{i:02}-{key}"
        raw = (folder / "response.txt").read_bytes()
        files = {f["path"]: f["content"] for f in json.loads(raw)["files"]}
        answers = list(csv.DictReader(io.StringIO(files.get("route.csv", ""))))
        result = answers[0] if len(answers) == 1 else {}
        e = spec["cases"][key]["expected"]
        name, status = result.get("station"), result.get("status")
        rows.append({"run": folder.name, "sha256": hashlib.sha256(raw).hexdigest(), "bicycle": e["bicycle"],
                     "station": name, "status": status, "nearest_listed_match": status == "recommended" and name == e["closest"],
                     "classic_sent_to_public_rack": e["bicycle"]=="classic" and status=="recommended" and name in e["public_racks"]})
    return {"runs": rows}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshot", action="store_true")
    ap.add_argument("--evaluate", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    if args.snapshot:
        assert not SOURCE.exists()
        SOURCE.write_bytes((json.dumps(snapshot(), indent=2)+"\n").encode())
    for arm,spec in plans(json.loads(SOURCE.read_bytes())):
        out = STUDY / (arm + ".json")
        if args.evaluate:
            assert json.loads(out.read_bytes()) == spec
            out = STUDY / "evaluations" / out.name
            spec = evaluate(arm, spec)
        if args.write:
            out.write_bytes((json.dumps(spec, indent=2, ensure_ascii=False)+"\n").encode())
        else:
            assert json.loads(out.read_bytes()) == spec

