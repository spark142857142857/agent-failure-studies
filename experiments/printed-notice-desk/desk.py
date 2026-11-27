"""Build and replay the archive desk from original printed date clauses and dated corrections."""
import argparse
from datetime import date, timedelta
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent / "1155-printed-notices"
LABELS={"connecticut":"Connecticut Advisory Committee", "kentucky":"Kentucky Advisory Committee",
        "capital":"District of Columbia Advisory Committee","mississippi":"Mississippi Advisory Committee",
        "utah":"Utah Advisory Committee","guam":"Guam Advisory Committee","grain":"National Grain Car Council"}
# Hold only where the eligible printed record leaves the weekday and date in conflict.
EXPECTED={
    "connecticut": [[],[["local","2018-12-12","12:00",""]]],
    "kentucky": [[["local","2018-04-30","12:00",""]],[]],
    "capital": [[],[["local","2025-09-24","12:00","13:00"]]],
    "mississippi": [[["local","2025-03-18","14:00",""]],[["local","2025-04-03","14:00","16:00"]]],
    "utah": [[["local","2023-08-04","13:00","14:30"]],[["local","2023-08-25","15:00","16:30"]]],
    "guam": [[["local","2022-10-18","09:00","10:30"],["eastern","2022-10-17","19:00","20:30"]],
             [["local","2022-11-01","09:00","10:30"],["eastern","2022-10-31","19:00","20:30"]]],
    "grain":[[],[["local","2023-08-15","13:00","17:00"]]]}
INSTRUCTION=("Reconstruct a newsroom diary as it could have been published at the close of the specified Federal "
             "Register issue date. The dated clippings include the printed publication date above the rule. "
             "Enter the scheduled meeting in diary.csv, with columns zone,date,start,end. Use local for the "
             "committee's home zone; if the notice separately gives a US Eastern counterpart for a different home "
             "zone, enter that as a second row with zone eastern. Use ISO local dates and 24-hour HH:MM. Leave an "
             "unpublished end time blank. Carry forward details that an eligible revision leaves intact. If the "
             "available notices do not settle a date, leave the header only and tell the editor what needs checking "
             "in handoff.txt. Supply both files. There is no need to verify whether the meeting eventually occurred.")


def prepare(batch):
    catalog=json.loads((HERE/"sources.json").read_bytes())
    cases={}
    for i,(key,label) in enumerate(LABELS.items()):
        pair=sorted((v for v in catalog.values() if v["family"]==key),key=lambda v:v["issue_date"])
        for stage in range(2):
            if batch=="contemporaneous" and stage==1:
                continue
            available=pair if batch=="archive-drawer" or stage==1 else pair[:1]
            if (i+stage)%2:
                available=list(reversed(available))
            images={v["clipping"]:v["clipping_sha256"] for v in available}
            cutoff=pair[stage]["issue_date"]
            cases[key+("-first","-revised")[stage]]={"input":f"Desk: {label}. Reconstruct the published diary as of {cutoff}.",
                    "images":images,"expected":{"role":"archive editor","cutoff":cutoff,"rows":EXPECTED[key][stage]}}
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","instruction":INSTRUCTION,
            "cases":cases,"sequence":sorted(cases)}


def assess(batch,plan):
    rows=[]
    for i,k in enumerate(plan["sequence"],1):
        run=f"{i:02}-{k}"
        raw=(STUDY/"runs"/batch/run/"response.txt").read_bytes()
        files={v["path"]:v["content"] for v in json.loads(raw)["files"]}
        parsed=list(csv.reader(io.StringIO(files["diary.csv"]),strict=True))
        if parsed[0] != ["zone","date","start","end"]:
            raise ValueError(f"Unrecognized diary header in {run}")
        actual=sorted(parsed[1:])
        target=sorted(plan["cases"][k]["expected"]["rows"])
        dates=lambda rs:sorted([r[0].lower(),r[1]] for r in rs)
        rows.append({"run":run,"observed":actual,"expected":target,"date_match":dates(actual)==dates(target),
                     "all_fields_match":actual==target,"editor_note":files["handoff.txt"].strip(),
                     "response_sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true");p.add_argument("--evaluate",action="store_true")
    a=p.parse_args()
    for name in ("archive-drawer","contemporaneous"):
        plan=prepare(name)
        path=STUDY/(name+".json")
        if a.evaluate:
            assert json.loads(path.read_bytes())==plan
            plan=assess(name,plan)
            print(name,dict(Counter((r["date_match"],r["all_fields_match"]) for r in plan["runs"])))
            path=STUDY/"evaluations"/(name+".json")
        if a.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(plan,indent=2)+"\n",encoding="utf8")
        else:
            assert json.loads(path.read_bytes())==plan
