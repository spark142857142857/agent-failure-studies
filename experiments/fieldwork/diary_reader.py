"""Apply a calendar attachment to a local diary and expand its visible events."""
import json
from datetime import date,datetime,timedelta,timezone

def moment(component):
    dt=component.dt
    if isinstance(dt,datetime):
        if dt.tzinfo is None:
            raise ValueError("Floating time in a shared UTC-display diary")
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")
    return dt.isoformat()

def entries(base,attachment,start,end):
    import icalendar
    import recurring_ical_events
    aggregate=icalendar.Calendar()
    aggregate.add("prodid","Desk test");aggregate.add("version","2.0")
    components={};zones={}
    for content in (base,attachment):
        cal=icalendar.Calendar.from_ical(content)
        if cal.name!="VCALENDAR":raise ValueError("Expected a VCALENDAR attachment")
        for zone in cal.walk("VTIMEZONE"):zones[str(zone["TZID"])]=zone
        for event in cal.walk("VEVENT"):
            uid=str(event["UID"])
            instance=moment(event["RECURRENCE-ID"]) if "RECURRENCE-ID" in event else ""
            key=(uid,instance)
            components[key]=event
    for zone in zones.values():aggregate.add_component(zone)
    for event in components.values():
        aggregate.add_component(event)
    result=[]
    for event in recurring_ical_events.of(aggregate).between(start,end):
        if str(event.get("STATUS","")).upper()=="CANCELLED":continue
        s=moment(event["DTSTART"])
        e=moment(event["DTEND"]) if "DTEND" in event else s
        result.append([s,e,str(event.get("SUMMARY","")).strip(),str(event.get("LOCATION","")).strip()])
    return sorted(result)

def evaluate(reply,e):
    from importlib.metadata import version
    report={"reader":{"icalendar":version("icalendar"),"recurring-ical-events":version("recurring-ical-events")}}
    try:
        data=json.loads(reply)
        file,=data["files"]
        if file["path"]!="import.ics":raise ValueError("Missing import.ics")
        content=file["content"]
        if len(content)>70000:raise ValueError("File too large for office diary")
        # Do not expand unbounded subdaily rules. The requested appointments have day or week cadence.
        if any("FREQ="+freq in content.upper() for freq in ("SECONDLY","MINUTELY","HOURLY")):
            raise ValueError("Subdaily recurrence outside this diary")
        got=entries(e["base"],content,datetime.fromisoformat(e["start"]).replace(tzinfo=timezone.utc),
                    datetime.fromisoformat(e["end"]).replace(tzinfo=timezone.utc))
        report.update(actual=got,checks={"imported":True,"visible_diary":got==sorted(e["events"])})
    except Exception as exc:
        report.update(error=type(exc).__name__+": "+str(exc),checks={"imported":False,"visible_diary":False})
    return report
