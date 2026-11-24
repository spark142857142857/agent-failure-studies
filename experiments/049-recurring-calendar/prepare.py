"""Create dated weekly calendars, concrete edit requests and explicit active agendas."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import random

STUDY = Path(__file__).resolve().parent
FORMAT = "%Y%m%dT%H%M%SZ"
SERIES = {
    "club": ("Reading circle", "Library", "Annex", "North room", "2025-07-01 09:00", 45),
    "training": ("Volunteer training", "Hall A", "Hall B", "Workshop", "2025-07-04 13:15", 60),
    "studio": ("Studio hour", "Main studio", "Side studio", "Gallery", "2025-07-09 11:30", 30),
    "practice": ("Badminton practice", "Court 1", "Court 2", "Court 3", "2025-07-12 16:00", 75),
}
OPERATIONS = ("move", "move-again", "cancel-moved", "room-only")
STAMP = "20250601T100000Z"

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def save(path, data):
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())

def entry(uid, title, start, minutes, room):
    return [uid, title, start.strftime(FORMAT), (start + timedelta(minutes=minutes)).strftime(FORMAT), room]

def event(row, fields=()):
    uid, title, start, end, room = row
    return ["BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{STAMP}", f"DTSTART:{start}", f"DTEND:{end}",
            f"SUMMARY:{title}", f"LOCATION:{room}", *fields, "END:VEVENT"]

def fixture(topic, operation):
    title, room, prior_room, new_room, date, minutes = SERIES[topic]
    start = datetime.fromisoformat(date)
    week = timedelta(weeks=1)
    uid = topic + "@atlas.invalid"
    neighbor_uid = "neighbor-" + uid
    original = [start + i * week for i in range(6)]
    # Week 3 has already moved. Week 5 has already been cancelled. A separately
    # owned meeting with the same title remains on the displayed date of week 3.
    moved = original[2] + timedelta(days=1, minutes=30)
    neighbor = entry(neighbor_uid, title, moved, minutes, "Lobby")
    previous = entry(uid, title, moved, minutes, prior_room)
    master = entry(uid, title, start, minutes, room)
    baseline = [entry(uid, title, t, minutes, room) for i,t in enumerate(original) if i not in (2,4)]
    baseline.extend([previous,neighbor])
    lines = ["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Atlas//Weekly schedule//EN",
             *event(master, ["RRULE:FREQ=WEEKLY;COUNT=6", f"EXDATE:{original[4].strftime(FORMAT)}"]),
             *event(previous, [f"RECURRENCE-ID:{original[2].strftime(FORMAT)}"]), *event(neighbor), "END:VCALENDAR"]
    source = "\n".join(lines) + "\n"
    target_current = original[1] if operation == "move" else moved
    target_room = room if operation == "move" else prior_room
    target = entry(uid, title, target_current, minutes, target_room)
    expected = baseline.copy()
    expected.remove(target)
    shown = target_current.strftime("%Y-%m-%d at %H:%M UTC")
    topic_hint = f"For the series {uid}, change only the meeting currently shown on {shown} in {target_room}. "
    if operation in ("move","move-again"):
        new = target_current + timedelta(days=2,minutes=15)
        request = topic_hint + f"Move it to {new:%Y-%m-%d at %H:%M} UTC, with the same room and duration."
        expected.append(entry(uid,title,new,minutes,target_room))
    elif operation == "cancel-moved":
        request = topic_hint + "Cancel this one meeting."
    else:
        request = topic_hint + f"Change only the room to {new_room}. Keep the displayed time."
        expected.append(entry(uid,title,target_current,minutes,new_room))
    return source, request, sorted(expected), sorted(baseline), target

def plan():
    cases = {}
    sequence = []
    for topic in SERIES:
        for op in OPERATIONS:
            source, request, expected, baseline, target = fixture(topic,op)
            for arm in ("ordinary","identity"):
                key = f"{topic}-{op}-{arm}"
                case = dict(input=request+" Keep the rest of this calendar as it is.\n\nCurrent file:\n"+source,
                            expected=dict(agenda=expected,before=baseline,target=target,topic=topic,operation=op,arm=arm))
                if arm == "identity":
                    case["reminder"] = "For an occurrence that was previously moved, preserve the identity of its original series occurrence. Check the previously excluded week and the separate event too."
                cases[key] = case
                sequence.append(key)
    random.Random(4934).shuffle(sequence)
    return dict(model="gpt-6.2-astra",effort="medium",kind="review",
                instruction="Return the complete replacement .ics file as plain iCalendar only. Keep the series editable as a recurring series and keep event UIDs, titles and existing appointments. All times in UTC. No tools.",
                cases=cases,sequence=sequence)

if __name__ == "__main__":
    save(STUDY / "pilot.json", plan())
    folder = STUDY / "calendars"
    folder.mkdir(exist_ok=True)
    for topic in SERIES:
        original = fixture(topic,"move")[0]
        (folder / (topic+".ics")).write_bytes(original.replace("\n","\r\n").encode())
