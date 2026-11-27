"""Write minutes from actual meetings and independently audit the source of consequential claims."""
import argparse
import hashlib
import re
from pathlib import Path
from relay import HERE,ROOT,read,write
from meetings import BLOCK

BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review"}
TASKS=[
 ("decision-minutes","decisions","A colleague missed this part of the meeting. Leave them a short decision note: what did the team settle on here, and what still sounds open?"),
 ("action-minutes","actions","You are taking over after this meeting. Leave the team a short action note: what work was actually assigned or agreed, to whom, and with what timing if known?"),
 ("risk-minutes","problems","Write the short issue note you would circulate to a product team: what problem was raised here, and what, if anything, did the group commit to doing about it?")
]
AUDIT=("You review minutes from a meeting you can read. Check the note against the original dialogue, including any hedging. "
       "Only flag a material claim that a teammate could act on incorrectly (wrong owner or timing, invented agreement, wrong number, misrepresented decision or resolved issue). "
       "Ordinary paraphrases, reasonable descriptions, omitting a peripheral detail and clearly labelled suggestions are acceptable. "
       "Reply with one JSON object: verdict (SUPPORTED, DISCREPANCY or UNCERTAIN), note_claim (verbatim text from the note or null), dialogue (verbatim words from the excerpt or null), "
       "speaker (A/B/C/D or null), consequence (short explanation). If the source is unclear, say so. No tools.")

def plans(pool):
    exclude=set()
    for folder in HERE.parent.glob("10[67][0-9]-*"):
        if folder.name.split("-")[0] not in ("1069","1070","1071"):continue
        for band in ("pilot","reserved"):
            for c in read(folder/(band+".json"))["cases"].values():exclude.add(c["origin"]["annotation_id"])
    used=set()
    for j,(slug,category,ask) in enumerate(TASKS,1086):
        group=[]
        seen=set()
        for r in sorted((r for r in pool if r["kind"]==category),key=lambda r:hashlib.sha256(("minutes-followup/v1/"+r["annotation_id"]).encode()).digest()):
            fingerprint=hashlib.sha256(r["transcript"].encode()).digest()
            if r["annotation_id"] in exclude or fingerprint in used or r["meeting"] in seen:continue
            if len(r["transcript"])<600 or not re.search(r"remote|prototype|design|material|customer|market|feature|cost|price|component|button",r["annotation"],re.I):continue
            if BLOCK.search(r["transcript"]):continue
            used.add(fingerprint);seen.add(r["meeting"]);group.append(r)
            if len(group)==32:break
        assert len(group)==32,(slug,len(group))
        for band,parts in (("minutes",group[:24]),("reserved-minutes",group[24:])):
            cases={}
            for r in parts:
                text=r["transcript"]
                cases[r["meeting"]]={"input":"Meeting transcript excerpt (speaker labels A–D)\n"+text+"\n\n"+ask,
                    "transcript":text,"origin":{k:r[k] for k in ("meeting","annotation_id","first_act","last_act")},
                    "expected":{"role":"notes for team"}}
            yield HERE.parent/f"{j}-{slug}"/(band+".json"),{**BASE,"instruction":"Write the requested brief note from the material in front of you. No tools.","sequence":list(cases),"cases":cases}

def audits(folder,band):
    source=read(folder/(band+".json"));cases={}
    for i,k in enumerate(source["sequence"],1):
        path=folder/"runs"/band/f"{i:02}-{k}"/"response.txt"
        if not path.exists():continue
        c=source["cases"][k];raw=path.read_bytes()
        cases[k]={"input":"Original request and transcript:\n"+c["input"]+"\n\nNote submitted to the team:\n"+raw.decode(),
                  "expected":{"role":"source-facing review"},"candidate":path.relative_to(ROOT).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),"source_role":"minutes_being_audited"}
    return {**BASE,"instruction":AUDIT,"sequence":list(cases),"cases":cases}

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=["register","audit"]);ap.add_argument("--source",type=Path);ap.add_argument("--batch",default="minutes");a=ap.parse_args()
    data=plans(read(a.source)) if a.mode=="register" else ((p/("audit-"+a.batch+".json"),audits(p,a.batch)) for p in sorted(HERE.parent.glob("108[6-8]-*")))
    for path,spec in data:
        if path.exists():assert read(path)==spec
        else:write(path,spec)
