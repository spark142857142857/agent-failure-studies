"""Construct a repeatable mix of ordinary counter requests and documented timetable boundary checks."""
import hashlib
import json
from datetime import date, datetime, time, timedelta

from feed import HERE, ROUTES, load
from timetable import expand, expected


def rank(value):
    return hashlib.sha256(("station-counter-v1/" + value).encode()).digest()


def request(route, origin, destination, ready, group):
    return {"route": route, "origin": origin, "destination": destination, "ready": ready.isoformat(" "), "group": group}


def make(name):
    data = load(name)
    rides = expand(data)
    start, end = date.fromisoformat(data["start"]), date.fromisoformat(data["end"])
    # A service running after midnight on the day before the archive starts is outside the evidence.
    days = [start + timedelta(days=i) for i in range(1, (end - start).days + 1)]
    candidates = []
    for route, stations in ROUTES.items():
        for origin in stations:
            for dest in stations:
                if origin == dest:
                    continue
                for day in days:
                    for clock in (time(7, 45), time(12, 15), time(17, 30), time(21, 15)):
                        candidates.append(request(route, origin, dest, datetime.combine(day, clock), "daytime"))
    chosen = []
    for route in ROUTES:
        group = [r for r in candidates if r["route"] == route]
        chosen.extend(sorted(group, key=lambda r: rank(json.dumps(r)))[:10])
    # Distinct actual train runs supply the overnight probes. Do not count multiple station pairs
    # on a single physical run as independent overnight departures.
    overnight = []
    boundary = []
    for (route, origin, dest), options in rides.items():
        for dep, arr, trip, service_day in options:
            if dep.date() not in days:
                continue
            if dep.date() > service_day:
                ready = dep - timedelta(minutes=3)
                if ready.date() > start:
                    overnight.append((trip, service_day, request(route, origin, dest, ready, "after midnight")))
            if dep.date() > start and dep.hour < 21 and arr.date() == dep.date():
                boundary.append((trip, service_day, request(route, origin, dest, dep, "at departure")))
    for options, limit in ((overnight, 15), (boundary, 5)):
        seen = set()
        for trip, service_day, r in sorted(options, key=lambda x: rank(str(x))):
            if (trip, service_day) in seen:
                continue
            seen.add((trip, service_day))
            chosen.append(r)
            if len(seen) == limit:
                break
    # These real holiday departures also serve as controls against dropping calendar additions.
    tid_service = {tid: service for tid, _, service in data["trips"]}
    adds = {(s, d) for s, d, a in data["exceptions"] if a == 1}
    changed = []
    for r in candidates:
        result, day = expected(rides, r)
        if result and (tid_service[result[0]], day) in adds:
            changed.append(r | {"group": "added holiday service"})
    seen = set()
    for r in sorted(changed, key=lambda r: rank(json.dumps(r))):
        key = tuple(expected(rides, r)[0])
        if key not in seen:
            seen.add(key)
            chosen.append(r)
        if len(seen) == 10:
            break
    unique = {}
    for r in chosen:
        k = (r["route"], r["origin"], r["destination"], r["ready"])
        if k not in unique:
            unique[k] = r
    rows = []
    for r in unique.values():
        answer, service_day = expected(rides, r)
        rows.append(r | {"expected": answer, "service_day": service_day})
    return {"archive": name, "queries": rows}


if __name__ == "__main__":
    import argparse
    from collections import Counter
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for name in ("november", "december"):
        result = make(name)
        path = HERE / (name + "-requests.json")
        if args.write:
            path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
        elif json.loads(path.read_bytes()) != result:
            raise ValueError(f"Request or expected departure changed for {name}")
        print(name, len(result["queries"]), Counter(r["group"] for r in result["queries"]),
              "with service", sum(bool(r["expected"]) for r in result["queries"]))
