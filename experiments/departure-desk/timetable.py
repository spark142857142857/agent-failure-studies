"""Enumerate scheduled direct rides independently of any submitted SQLite query."""
from collections import defaultdict
from datetime import date, datetime, time, timedelta

from feed import load


def active_services(data, day):
    text = day.isoformat()
    active = {row[0] for row in data["calendar"] if row[1] <= text <= row[2] and row[3 + day.weekday()]}
    for service, when, action in data["exceptions"]:
        if when == text:
            if action == 1:
                active.add(service)
            elif action == 2:
                active.discard(service)
            else:
                raise ValueError(f"Unexpected calendar exception {action}")
    return active


def expand(data):
    calls = defaultdict(list)
    for trip, station, seq, arr, dep, pickup, dropoff in data["calls"]:
        calls[trip].append((seq, station, arr, dep, pickup, dropoff))
    rides = defaultdict(list)
    day = date.fromisoformat(data["start"])
    end = date.fromisoformat(data["end"])
    while day <= end:
        midnight = datetime.combine(day, time())
        active = active_services(data, day)
        for trip, route, service in data["trips"]:
            if service not in active:
                continue
            stops = sorted(calls[trip])
            for i, (_, orig, _, dep, pickup, _) in enumerate(stops):
                if pickup != 0 or dep is None:
                    continue
                for _, dest, arr, _, _, dropoff in stops[i + 1:]:
                    if dropoff != 0 or arr is None or orig == dest:
                        continue
                    if arr < dep:
                        raise ValueError("Arrival before the scheduled boarding")
                    rides[route, orig, dest].append((midnight + timedelta(seconds=dep), midnight + timedelta(seconds=arr), trip, day))
        day += timedelta(days=1)
    for values in rides.values():
        values.sort()
    return rides


def expected(rides, request):
    ready = datetime.fromisoformat(request["ready"])
    deadline = ready + timedelta(minutes=90)
    options = rides.get((request["route"], request["origin"], request["destination"]), ())
    for dep, arr, trip, service_day in options:
        if ready <= dep <= deadline:
            return [trip, dep.isoformat(" "), arr.isoformat(" ")], service_day.isoformat()
    return [], None
