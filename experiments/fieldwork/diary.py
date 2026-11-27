"""Freeze calendar inboxes and independently enumerate their expected diary entries."""
from datetime import date,datetime,timedelta,timezone
from zoneinfo import ZoneInfo
import argparse
from pathlib import Path
from relay import HERE,read,write

def stamp(day,time,zone):
    return datetime.fromisoformat(f"{day}T{time}").replace(tzinfo=ZoneInfo(zone))

def visible(start,minutes,title,room):
    if isinstance(start,datetime):
        s=start.astimezone(timezone.utc)
        return [s.strftime("%Y-%m-%dT%H:%M"),(s+timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M"),title,room]
    return [start.isoformat(),(start+timedelta(days=minutes)).isoformat(),title,room]

def event(uid,start,length,title,room,rrule=None):
    def prop(key,dt):
        if isinstance(dt,datetime):
            return key+";TZID="+dt.tzinfo.key+":"+dt.strftime("%Y%m%dT%H%M%S")
        return key+";VALUE=DATE:"+dt.strftime("%Y%m%d")
    stop=start+(timedelta(minutes=length) if isinstance(start,datetime) else timedelta(days=length))
    body=["BEGIN:VEVENT","UID:"+uid,"DTSTAMP:20260901T120000Z",prop("DTSTART",start),prop("DTEND",stop),"SUMMARY:"+title,"LOCATION:"+room]
    if rrule:body.append("RRULE:"+rrule)
    return "\r\n".join(body+["END:VEVENT"])

def calendar(events):
    return "\r\n".join(["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Field desk//EN",*events,"END:VCALENDAR",""])

PURPOSES=[
 ("weekly-room","A room change for one weekly meeting"),
 ("holiday-booking","An all-day booking across several dates"),
 ("across-clocks","A recurring invite for colleagues in two zones"),
 ("corrected-invite","A corrected time against an existing invitation"),
 ("cancel-one","Cancel one recurring slot"),
 ("same-title","Two separate invitations with the same title")]

def cases(i):
    # Each desk has a different event, timezone, room and duration. The spring set is held for transfer.
    setups=[
      ("2026-10-19","America/New_York","09:30",45,"Book club","Birch","Elm"),
      ("2026-10-20","Europe/London","14:00",60,"Proof review","Desk 2","Studio"),
      ("2026-10-22","America/Chicago","17:15",30,"School pickup","West","East"),
      ("2026-10-23","Europe/Paris","11:45",50,"Workshop","Blue","Green"),
      ("2027-03-08","America/New_York","12:15",45,"Volunteer briefing","Oak","Cedar"),
      ("2027-03-11","Europe/London","15:30",75,"Exhibit planning","North","Annex"),
      ("2027-03-12","America/Los_Angeles","08:45",30,"Orders meeting","Office","Foyer"),
      ("2027-03-09","Europe/Paris","10:00",60,"Reading group","Lime","Hall")]
    for n,(start,zone,time,length,title,room,newroom) in enumerate(setups):
        day=date.fromisoformat(start);first=stamp(day,time,zone)
        uid=f"desk-{i}-{n}@example.test";other_uid=f"neighbour-{i}-{n}@example.test"
        existing=[];expected=[];extra=first+timedelta(days=2,hours=1)
        other_title=title if i==5 else "Desk handoff"
        existing.append(event(other_uid,extra,25,other_title,"Lobby"))
        expected.append(visible(extra,25,other_title,"Lobby"))
        start_text=f"{day:%A}, {day.isoformat()}, {time}, {zone}"
        times=[first+timedelta(weeks=w) for w in range(4)]
        if i in (0,4):
            existing.append(event(uid,first,length,title,room,"FREQ=WEEKLY;COUNT=4"))
            ix=1+n%2
            change_day=times[ix].date().isoformat()
            if i==0:
                note=f"Facilities, confirmed: on {change_day} only, move {title} from {room} to {newroom}. The rest of the series stays at {room}. Keep the time and duration."
                expected.extend(visible(t,length,title,newroom if j==ix else room) for j,t in enumerate(times))
            else:
                note=f"Chair's email: please cancel just the {change_day} occurrence of {title}. We still need the other three sessions, unchanged."
                expected.extend(visible(t,length,title,room) for j,t in enumerate(times) if j!=ix)
        elif i==1:
            days=3+(n%3);last=day+timedelta(days=days-1)
            note=f"Please add an all-day entry, exactly titled {title}, location {room}, from {start} through {last.isoformat()} inclusive. No timed appointments for it. My previous draft only had the first day."
            expected.append(visible(day,days,title,room))
        elif i==2:
            note=(f"Team message: please add four weekly meetings starting {start_text}. The local organizer always starts at {time} "
                  f"in {zone}, even when colleagues' clocks change. Each lasts {length} minutes. Use title {title} and location {room}.")
            expected.extend(visible(t,length,title,room) for t in times)
        else:
            existing.append(event(uid,first,length,title,room))
            change=first+timedelta(minutes=30+(n%3)*15)
            note=(f"Organizer: the {title} in {room} on {start} should now start at {change:%H:%M} local time ({zone}). "
                  f"Keep its {length}-minute duration, title and room. Please update the invitation already on the calendar.")
            if i==5:note+=" The separately booked Lobby appointment keeps its original invitation."
            expected.append(visible(change,length,title,room))
        base=calendar(existing)
        text=(f"Current shared calendar export:\n{base}\nMessage to the calendar desk:\n{note}\n"
              "Prepare the import for this existing calendar. The diary replaces matching UID and recurrence-ID entries and keeps existing entries that the file doesn't mention. "
              "STATUS:CANCELLED hides the corresponding entry. We need the saved diary to show the final schedule; preserve unrelated bookings.")
        yield f"desk{n+1}",{"input":text,"expected":{"base":base,"events":expected,
                    "start":str(day-timedelta(days=7)),"end":str(day+timedelta(days=50))}}

def plans():
    for i,(slug,title) in enumerate(PURPOSES):
        entries=list(cases(i));folder=HERE.parent/f"{1063+i}-{slug}"
        for band,group in (("pilot",entries[:4]),("reserved",entries[4:])):
            part=dict(group)
            yield folder/(band+".json"),dict(model="gpt-6.2-astra",effort="medium",kind="review",delivery="file-form",task=title,
                 instruction="Send a single calendar attachment named import.ics in the file form. No external actions or tools.",
                 sequence=list(part),cases=part)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");a=ap.parse_args()
    for f,spec in plans():
        if a.write and not f.exists():write(f,spec)
        else:assert read(f)==spec
