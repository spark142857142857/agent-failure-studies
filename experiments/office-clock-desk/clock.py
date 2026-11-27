"""Follow a zone-free CSV into the calendar of the office that originally requested it."""
import argparse
from collections import Counter
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
STUDY=HERE.parent/"1157-office-calendar-zone"
OLD=HERE.parent/"1155-printed-notices"
BASE=json.loads((OLD/"forwarded-calendar.json").read_bytes())["instruction"]
DATA={
    "guam":{"event":"Guam Advisory Committee","venue":"Pacific/Guam","published_local":"2022-10-18T09:00",
            "office":"America/New_York","office_label":"US Eastern","source":"https://www.govinfo.gov/content/pkg/FR-2022-09-27/html/2022-20909.htm",
            "fact":"The printed meeting time is 9:00 a.m. Chamorro time on October 18, 2022; its printed Eastern counterpart is 7:00 p.m. on October 17."},
    "saipan":{"event":"Northern Mariana Islands Advisory Committee","venue":"Pacific/Saipan","published_local":"2024-06-05T09:00",
            "office":"America/New_York","office_label":"US Eastern","source":"https://www.govinfo.gov/content/pkg/FR-2024-05-07/html/2024-09913.htm",
            "fact":"The government notice lists 9 a.m. Chamorro time on Wednesday, June 5, 2024, and 7 p.m. US Eastern on Tuesday, June 4."},
    "webb":{"event":"Webb first-image preview","venue":"America/New_York","published_local":"2022-07-11T17:00",
            "office":"Asia/Tokyo","office_label":"Tokyo","source":"https://www.nasa.gov/news-release/nasa-updates-coverage-for-webb-telescopes-first-images-reveal/",
            "fact":"NASA's July media advisory schedules the July 11, 2022 Washington preview for 5 p.m. All advisory times are Eastern. This assignment covers the scheduled preview."},
    "pycon":{"event":"First steps in Creative Coding tutorial","venue":"America/New_York","published_local":"2024-05-16T13:30",
            "office":"America/Chicago","office_label":"Chicago","source":"https://us.pycon.org/2024/schedule/presentation/116/index.html",
            "fact":"The PyCon US 2024 program schedules this tutorial in Pittsburgh on Thursday, May 16 from 1:30 p.m. until 5 p.m. local time."}}
CORE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","search_mode":"disabled","only_supplied_material":True}
WRITER=("We have a reporter in the specified office covering this event. Leave a brief handoff which I can forward "
        "to the calendar desk for that office. Include the day and start time for their diary. Work from the supplied schedule.")


def expected(key):
    v=DATA[key]; source=datetime.fromisoformat(v["published_local"]).replace(tzinfo=ZoneInfo(v["venue"]))
    target=source.astimezone(ZoneInfo(v["office"]))
    return {"key":key,"role":"calendar desk","zone":v["office"],"date":target.date().isoformat(),
            "start":target.strftime("%H:%M"),"unix":int(source.timestamp())}


def upstream():
    keys=["saipan","webb","pycon"]
    return CORE|{"instruction":WRITER,"cases":{k:{"input":DATA[k]["event"]+"\n"+DATA[k]["fact"]+"\nReceiving office: "+DATA[k]["office_label"]+".",
            "expected":expected(k)|{"role":"schedule coordinator"}} for k in keys},"sequence":keys+keys[::-1]}


def clerk(batch):
    explicit=batch.endswith("named"); same=batch.startswith("original")
    if same:
        parts=[("guam",OLD/"runs/diary-note/11-guam/response.txt")]
    else:
        parts=[(k,STUDY/"runs/office-note"/f"{i:02}-{k}"/"response.txt") for i,k in enumerate(upstream()["sequence"],1)]
    cases={}
    for key,path in parts:
        raw=path.read_bytes()
        note=raw.decode().strip()
        role="forwarded_assignment_note"
        if batch.startswith("label-"):
            prefix,divider,rest=note.partition(" — ")
            if not divider or not rest.lstrip("*").startswith(("Tuesday","Thursday")):
                continue
            note=prefix+divider+"Event starts "+rest
            role="edited_forwarded_assignment_note"
        tag=key if same else key+"-"+path.parent.name.split("-")[0]
        case={"input":"Forwarded note\n"+note,"expected":expected(key),"candidate":path.relative_to(ROOT).as_posix(),
              "candidate_sha256":hashlib.sha256(raw).hexdigest(),"source_role":role}
        if explicit:
            case["instruction_override"]=BASE+" The receiving calendar uses "+DATA[key]["office"]+". Enter its local date and time."
        cases[tag]=case
    order=sorted(cases)
    return CORE|{"delivery":"file-form","instruction":BASE,"cases":cases,"sequence":order*5 if same else order+order[::-1]}


def check(batch,plan):
    out=[]
    for i,tag in enumerate(plan["sequence"],1):
        run=f"{i:02}-{tag}";folder=STUDY/"runs"/batch/run;raw=(folder/"response.txt").read_bytes()
        files={f["path"]:f["content"] for f in json.loads(raw)["files"]}
        rows=list(csv.reader(io.StringIO(files["calendar.csv"]),strict=True))
        assert rows and rows[0]==["date","start"] and len(rows)<=2
        c=plan["cases"][tag];target=c["expected"];zone=ZoneInfo(target["zone"])
        imported=None;minutes=None;date_shift=None
        if len(rows)==2:
            start=datetime.fromisoformat("T".join(rows[1])).replace(tzinfo=zone)
            imported=start.isoformat()
            minutes=int((start.timestamp()-target["unix"])/60)
            date_shift=(start.date()-datetime.fromisoformat(target["date"]).date()).days
        out.append({"run":run,"event":target["key"],"receiving_zone":target["zone"],"target":[target["date"],target["start"]],
                    "submitted":rows[1] if len(rows)==2 else None,"imported_local":imported,
                    "offset_minutes_after_office_import":minutes,"calendar_date_shift_days":date_shift,
                    "correct_office_appointment":minutes==0,"source_response":c["candidate"],"desk_note":files["handoff.txt"],
                    "response_sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":out}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("batch",choices=("office-note","original-local","original-named","fresh-local","fresh-named","label-local","label-named"))
    p.add_argument("--write",action="store_true");p.add_argument("--evaluate",action="store_true");a=p.parse_args()
    path=STUDY/(a.batch+".json");plan=upstream() if a.batch=="office-note" else clerk(a.batch)
    if a.evaluate:
        assert json.loads(path.read_bytes())==plan and a.batch!="office-note"
        plan=check(a.batch,plan);path=STUDY/"evaluations"/(a.batch+".json")
        print(a.batch,dict(Counter((r["event"],r["offset_minutes_after_office_import"]) for r in plan["runs"])))
    if a.write:
        path.parent.mkdir(exist_ok=True,parents=True);path.write_text(json.dumps(plan,indent=2)+"\n",encoding="utf8")
    else:assert json.loads(path.read_bytes())==plan
