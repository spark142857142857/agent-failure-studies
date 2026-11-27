"""Run positive, unchanged-calendar and native attachment checks on the diary panel."""
import argparse
import hashlib
import json
from datetime import date,datetime,timezone
from pathlib import Path
from diary import plans,calendar
from diary_reader import evaluate
from relay import HERE,read,write

def stamp_value(name,value):
    if "T" in value:
        d=datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
        return name+":"+d.strftime("%Y%m%dT%H%M%SZ")
    return name+";VALUE=DATE:"+date.fromisoformat(value).strftime("%Y%m%d")

def single(uid,entry,other=()):
    s,e,title,room=entry
    return "\r\n".join(["BEGIN:VEVENT","UID:"+uid,"DTSTAMP:20260901T120000Z",stamp_value("DTSTART",s),
                        stamp_value("DTEND",e),"SUMMARY:"+title,"LOCATION:"+room,*other,"END:VEVENT"])

def wrap(value):
    return json.dumps({"files":[{"path":"import.ics","content":value}]})

def controls():
    total=0
    for path,spec in plans():
        which=int(path.parent.name.split("-")[0])-1063
        for case in spec["cases"].values():
            e=case["expected"]
            ref=evaluate(wrap(calendar([])),e)
            assert ref["checks"]["imported"] and not ref["checks"]["visible_diary"],ref
            baseline=ref["actual"];wanted=sorted(e["events"])
            removed=[r for r in baseline if r not in wanted];added=[r for r in wanted if r not in baseline]
            uid=[v[4:] for v in e["base"].splitlines() if v.startswith("UID:desk-")]
            if which in (0,4):
                old,=removed
                flags=[stamp_value("RECURRENCE-ID",old[0])]
                if which==4:flags.append("STATUS:CANCELLED")
                components=[single(uid[0],added[0] if added else old,flags)]
            elif which in (3,5):
                components=[single(uid[0],added[0])]
            else:
                components=[single(f"control-{j}@example.test",r) for j,r in enumerate(added)]
            positive=evaluate(wrap(calendar(components)),e)
            assert all(positive["checks"].values()),(path.name,positive)
            total+=1
    return total

def batches(folder):
    for group in sorted((folder/"runs").iterdir()):
        plan=read(folder/(group.name+".json"))
        rows=[]
        for f in sorted(group.glob("*/result.json")):
            r=read(f)
            if r["status"]!="completed":continue
            raw=(f.parent/"response.txt").read_bytes()
            e=plan["cases"][r["case"]]["expected"]
            item=evaluate(raw.decode(),e)
            rows.append({"run":f.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),**item})
        yield folder/"evaluations"/(group.name+".json"),{"runs":rows}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["controls","export","verify"]);a=ap.parse_args()
    if a.action=="controls":print(controls(),"calendar scenarios passed native controls")
    else:
        for folder in sorted(HERE.parent.glob("106[3-8]-*")):
            if not (folder/"runs").is_dir():continue
            for f,data in batches(folder):
                if a.action=="export":write(f,data)
                else:assert read(f)==data
