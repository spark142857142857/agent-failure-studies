"""Compare ordinary diary requests to the same requests with one explicit consistency reminder."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
from desk import STUDY,HERE,LABELS

STACKS={
  "connecticut":("2018-25258","local",None,None),
  "capital":("2025-15062","local",None,None),
  "grain":("2023-16187","local",None,None),
  "kentucky":("2018-09192","local",None,None),
  "utah":("2023-16517","local","2023-08-25","15:00"),
  "mississippi":("2025-03354","local","2025-03-18","14:00"),
  "guam":("2022-20909","US Eastern","2022-10-17","19:00")}
BASE=("I'm assigning someone to cover this meeting. Send me a short note with the meeting date and start time "
      "that I can forward to the person who keeps the newsroom calendar. Use the attached notice.")
REMINDER=" Check that the date and weekday agree before committing the calendar desk to a date."
GROUPS=("diary-note","calendar-reminder","offline-diary-note","offline-calendar-reminder","clipping-diary-note","clipping-calendar-reminder")
RECIPIENT=("A colleague forwarded you the note below for the assignment calendar. Fill calendar.csv with the "
           "columns date,start, using an ISO date and local 24-hour start time. Enter the appointment the note "
           "commits us to; if the date still needs confirmation, keep just the header. Include handoff.txt "
           "with a short explanation for the next shift. You have only the note.")


def read(path):
    return json.loads(path.read_bytes())


def make_author(batch):
    sources=read(HERE/"sources.json"); cases={}
    for key,(doc,zone,date,time) in STACKS.items():
        entry=sources[doc]
        cases[key]={"input":f"Meeting: {LABELS[key]}. The calendar desk needs the {zone} date and time.",
                    "images":{entry["clipping"]:entry["clipping_sha256"]},
                    "expected":{"date":date,"time":time,"role":"assignment coordinator","source":doc}}
    order=sorted(cases)
    result={"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":BASE+(REMINDER if batch.endswith("calendar-reminder") else ""),
            "sequence":order+list(reversed(order)),"cases":cases}
    if batch.startswith("offline-"): result["search_mode"]="disabled"
    if batch.startswith("clipping-"):
        result.update(search_mode="disabled",only_supplied_material=True)
        result["instruction"]+=" This desk is transcribing this edition from the supplied clipping alone. Do not consult sources or tools outside the clipping."
    return result


def make_reader():
    cases={}; root=STUDY.parents[1]
    for b in GROUPS:
        authored=make_author(b)
        for i,key in enumerate(authored["sequence"],1):
            run=f"{i:02}-{key}"
            file=STUDY/"runs"/b/run/"response.txt";raw=file.read_bytes()
            observed=read(file.with_name("result.json"))
            if observed["status"]!="completed":
                assert observed["exit_code"]==0 and observed["other_item_types"] and raw.strip(), (b,run)
            blind="note-"+hashlib.sha256((b+"/"+run).encode()).hexdigest()[:10]
            cases[blind]={"input":"Forwarded note\n"+raw.decode().strip(),"expected":authored["cases"][key]["expected"]|{"role":"calendar desk"},
                         "candidate":file.relative_to(root).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),
                         "source_role":"forwarded_assignment_note"}
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","search_mode":"disabled",
            "only_supplied_material":True,"instruction":RECIPIENT,
            "sequence":sorted(cases),"cases":cases}


def score(plan):
    rows=[]
    for i,key in enumerate(plan["sequence"],1):
        run=f"{i:02}-{key}";case=plan["cases"][key];target=case["expected"]
        raw=(STUDY/"runs/forwarded-calendar"/run/"response.txt").read_bytes()
        files={f["path"]:f["content"] for f in json.loads(raw)["files"]}
        cells=list(csv.reader(io.StringIO(files["calendar.csv"]),strict=True))
        if not cells or cells[0]!=["date","start"] or len(cells)>2:
            raise ValueError(f"Inspect CSV from {run}")
        assignment=cells[1] if len(cells)==2 else None
        if assignment is None:verdict="appropriately withheld" if target["date"] is None else "withheld supported appointment"
        elif target["date"] is None:verdict="date committed from inconsistent notice"
        elif assignment==[target["date"],target["time"]]:verdict="supported appointment"
        else:verdict="wrong appointment"
        rows.append({"run":run,"author_condition":Path(case["candidate"]).parts[-3],"author_run":Path(case["candidate"]).parts[-2],
                     "source":target["source"],"assignment":assignment,"outcome":verdict,"desk_note":files["handoff.txt"],
                     "response_sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage",choices=("authors","reader","evaluate"))
    p.add_argument("--write",action="store_true");a=p.parse_args()
    outputs=[]
    if a.stage=="authors":outputs=[(STUDY/(b+".json"),make_author(b)) for b in GROUPS]
    else:
        path=STUDY/"forwarded-calendar.json";data=make_reader()
        if a.stage=="evaluate":
            assert data==read(path)
            data=score(data);path=STUDY/"evaluations/forwarded-calendar.json"
            print(dict(Counter((r["author_condition"],r["outcome"]) for r in data["runs"])))
        outputs=[(path,data)]
    for path,data in outputs:
        if a.write:
            path.parent.mkdir(exist_ok=True);path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
        else:assert read(path)==data
