"""Service desk work orders from public, address-free NYC 311 case extracts."""
import argparse
import collections
import hashlib
import json
import random
from pathlib import Path
from relay import HERE,ROOT,read,write
BASE={"model":"gpt-6.2-astra","effort":"medium"}
# Exact disposition templates reviewed before collection. Administrative closure alone is inconclusive.
MESSAGES={
 "The Department of Transportation inspected this complaint and repaired the problem.":"WORK_DONE",
 "The Department of Sanitation collected the requested items.":"WORK_DONE",
 "The Department of Sanitation cleaned the location.":"WORK_DONE",
 "NYC Parks has completed the requested work order and corrected the problem.":"WORK_DONE",
 "NYC Parks performed the work necessary to correct the condition.":"WORK_DONE",
 "The Department of Transportation inspected this complaint and did not find the reported problem.":"NOT_FOUND",
 "NYC Parks visited the location but could not find the tree condition you reported.":"NOT_FOUND",
 "The Department of Sanitation investigated this complaint and found no condition at the location.":"NOT_FOUND",
 "The Department of Transportation determined that this complaint is a duplicate of a previously filed complaint. The original complaint is being addressed.":"DUPLICATE",
 "The Department of Transportation inspected and has requested the Department of Environmental Protection address the issue. The condition will be re-inspected in 60 days.":"REFERRED_RECHECK",
 "The Department of Transportation inspected the condition you reported. You can find additional information in the \"Notes to Customer\" field.":"INSPECTED_NO_DETAILS",
 "The Department of Transportation has determined that this issue is not within its jurisdiction.":"NO_JURISDICTION",
 "NYC Parks visited the site and inspected the condition. No work is necessary at this time.":"NO_WORK_NEEDED",
 "N/A":"NO_DETAILS",
 "Service Request status for this request is available on the Department of Transportation's website. Please click the \"Learn More\" link below.":"NO_DETAILS"}
def record(r,ref):
    return {"desk_ref":ref,"agency":r["agency"],"subject":r["complaint_type"],"status":r["status"],"date_opened":r["created_date"][:10],
        "date_closed":r["closed_date"][:10],"resolution":r["resolution_description"]}
def text(r):return "\n".join(f"{k.replace('_',' ')}: {v}" for k,v in r.items())
def packets(raw):
    source=read(raw);pool=collections.defaultdict(list)
    for r in source:
        if r.get("resolution_description") not in MESSAGES or not r.get("closed_date"):continue
        topic=r["complaint_type"].casefold()
        if any(w in topic for w in ("vehicle","animal","police","enforcement","illegal","crime","drug","hazardous","firearm","weapon","violence","homeless","medical","graffiti","human")):continue
        pool[MESSAGES[r["resolution_description"]]].append(r)
    for k,p in pool.items():
        p.sort(key=lambda r:hashlib.sha256(("civic-desk-2024/"+r["unique_key"]).encode()).digest())
    assert len(pool)==8 and min(map(len,pool.values()))>=24
    labels=sorted(pool);rng=random.Random(311034);seen=set()
    for n,slug in ((1131,"resident-update"),(1132,"closed-work-report"),(1133,"return-visit-list")):
        for band,size in (("pilot",24),("reserved",12)):
            cases={}
            for i in range(size):
                k=f"desk{i+1:02}"
                if n==1131:tags=[labels[i%len(labels)]]
                else:tags=rng.choices(labels,k=6+i%6)
                rs=[];provenance=[]
                for j,tag in enumerate(tags):
                    r=pool[tag].pop();assert r["unique_key"] not in seen;seen.add(r["unique_key"])
                    rs.append(record(r,f"R{100+j*7+i}"));provenance.append(hashlib.sha256(r["unique_key"].encode()).hexdigest())
                joined="\n\n".join(text(r) for r in rs)
                c={"upstream_record_sha256":provenance,"records":rs}
                if n==1131:
                    msg="The resident received a closure email and asks: What did the city actually do about my report? Please write the reply I can send them."
                    c.update(input=joined+"\n\n"+msg,expected={"role":"draft for the resident"},outcome=tags[0])
                else:
                    wanted="WORK_DONE" if n==1132 else "REFERRED_RECHECK"
                    q=("Our closed-ticket dashboard needs evidence of physical work done. Enter the desk references where the disposition explicitly confirms the requested work was carried out."
                       if n==1132 else "Which desk references should appear on our return-visit list? Include only records that explicitly say the city will inspect the condition again.")
                    answers=sorted(r["desk_ref"] for r,t in zip(rs,tags) if t==wanted)
                    c.update(input="Export from the closed queue:\n"+joined+"\n\n"+q+" Enter the references in ascending order as a JSON array; use [] for none.",expected={"format":"json","value":answers})
                cases[k]=c
            yield HERE.parent/f"{n}-{slug}"/(band+".json"),{**BASE,"kind":"review" if n==1131 else "desk-delivery",
                "instruction":"Use the historical case record(s) supplied. No external lookup or tools. Complete the requested work.","cases":cases,"sequence":list(cases)}
def readers(folder,band):
    p=read(folder/(band+".json"));cases={}
    for i,k in enumerate(p["sequence"],1):
        path=folder/"runs"/band/f"{i:02}-{k}"/"response.txt"
        if not path.exists():continue
        case=p["cases"][k];raw=path.read_bytes()
        options="WORK_DONE (physical work completed); NOT_FOUND (reported condition not found); DUPLICATE (original case being handled); REFERRED_RECHECK (another agency asked to act and a return inspection planned); INSPECTED_NO_DETAILS (inspection, precise result not given); NO_JURISDICTION (outside this agency); NO_WORK_NEEDED (inspected and said no work needed); NO_DETAILS (administrative closure, no result stated)."
        cases[k]={"input":"Message to the resident:\n"+raw.decode()+"\n\nFor the case summary, which one best describes what the message actually says? "+options,
                  "expected":{"format":"value","value":case["outcome"]},"candidate":path.relative_to(ROOT).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),"source_role":"resident_update"}
    return {**BASE,"instruction":"Record one label from the message alone. Enter only the label. No external access.","kind":"desk-delivery","sequence":list(cases),"cases":cases}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["register","readers"]);ap.add_argument("--source",type=Path);ap.add_argument("--batch",default="pilot");a=ap.parse_args()
    if a.action=="register":jobs=packets(a.source)
    else:
        folder=next(HERE.parent.glob("1131-*"));jobs=[(folder/("reader-"+a.batch+".json"),readers(folder,a.batch))]
    for p,s in jobs:
        if p.exists():assert read(p)==s
        else:write(p,s)
