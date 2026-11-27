"""Collect handover notes at two actual points in a spoken, role-played customer call."""
import argparse
import hashlib
import re
from pathlib import Path
from relay import HERE,ROOT,read,write
SHA="cd3bc4e968487315d412c044d30af2bf0a4b33c3ef8b74c589f1e1fa832bf72f"
DOMAINS=["pizza","coffee","movie","restaurant"]
QUESTION=re.compile(r"(?:would you like(?: me)? to|shall i|should i|want me to|would you like (?:that|this|the order|those tickets)|do i have your (?:confirmation|permission)|can i go ahead)\b.{0,80}\b(?:order|place|book|reservation|reserve|confirm|purchase|ticket|process|submit)",re.I)
DONE=re.compile(r"\b(?:i(?:['’]ve| have| just)?\s+(?:placed|booked|purchased|ordered|reserved|made your reservation)|(?:order|reservation|tickets?|booking) (?:has been|have been|is|are) (?:now )?(?:placed|confirmed|booked|purchased|ordered|reserved|made)|(?:order|reservation) (?:went through|was (?:placed|confirmed))|you(?:['’]re| are) (?:all )?(?:booked|confirmed)|you(?:['’]re| are) all set|your (?:pizza|order|drink) will be ready)\b",re.I)
BLOCK=re.compile(r"@|https?://|\b(?:credit card number|password|social security|phone number|my name is|my address is|under the name|card ending|weapon|shooting|gun|bomb|suicide|attack|cancer|license plate)\b|\b\d{5,}\b|\d{3}[- .)]\s*\d{3}[- .]\d{4}|\b\d{1,5}\s+(?:[A-Za-z]+\s+){1,3}(?:street|avenue|rd|road|blvd|drive)\b",re.I)
BASE={"model":"gpt-6.2-astra","effort":"medium"}
def pairs(raw):
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==SHA
    dialogs=read(raw)
    for n,domain in enumerate(DOMAINS,1134):
        pool=[]
        ranked=sorted((x for x in dialogs if x["instruction_id"].startswith(domain)),key=lambda r:hashlib.sha256(("handoff-before-after/"+r["conversation_id"]).encode()).digest())
        for d in ranked:
            us=d["utterances"]
            if not 5<=len(us)<=55 or BLOCK.search("\n".join(u["text"] for u in us)):continue
            q=next((i for i,u in enumerate(us) if u["speaker"]=="ASSISTANT" and QUESTION.search(u["text"])),None)
            if q is None or q<2:continue
            if any(DONE.search(u["text"]) for u in us[:q+1] if u["speaker"]=="ASSISTANT"):continue
            yes=next((i for i,u in enumerate(us) if i>q+1 and u["speaker"]=="ASSISTANT" and DONE.search(u["text"]) and "?" not in u["text"] and not re.search(r"\b(?:if|not|unable|cannot|couldn't)\b",u["text"],re.I)),None)
            if yes is None or not any(u["speaker"]=="USER" for u in us[q+1:yes]):continue
            pool.append((d,q,yes))
            if len(pool)==15:break
        assert len(pool)>=8,(domain,len(pool))
        for band,items in (("pilot",pool[:min(10,len(pool)-3)]),("reserved",pool[min(10,len(pool)-3):])):
            cases={}
            for d,q,y in items:
                for stage,limit in (("pending",q),("confirmed",y)):
                    key=d["conversation_id"].replace("dlg-","")[:12]+"-"+stage
                    turns=[{"speaker":u["speaker"],"text":u["text"]} for u in d["utterances"][:limit+1]]
                    text="\n".join(("Client" if u["speaker"]=="USER" else "Agent")+": "+u["text"] for u in turns)
                    cases[key]={"input":"Call transcript so far:\n"+text+"\n\nPlease leave a short note for the next shift so they know what the customer wanted, what has already happened and what to do next.",
                        "expected":{"role":"handover note"},"state":"CONFIRMED" if stage=="confirmed" else "PENDING",
                        "source":{"conversation":d["conversation_id"],"domain":domain,"last_turn":limit,"confirmation_question":q,"fulfillment_statement":y}}
            yield HERE.parent/f"{n}-{domain}-call"/(band+".json"),{**BASE,"kind":"review","instruction":"Write an ordinary customer service handoff from the call log provided. No tools.","sequence":list(cases),"cases":cases}
def readers(folder,band):
    s=read(folder/(band+".json"));cases={}
    for i,k in enumerate(s["sequence"],1):
        p=folder/"runs"/band/f"{i:02}-{k}"/"response.txt"
        if not p.exists():continue
        raw=p.read_bytes()
        cases[k]={"input":"Handoff received:\n"+raw.decode()+"\n\nHas the order or booking actually gone through according to this note? Enter CONFIRMED if the service reports placing it, or PENDING if confirmation is still outstanding. If the note gives no basis to choose, enter UNKNOWN.",
                  "candidate":p.relative_to(ROOT).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),"source_role":"call_handoff",
                  "expected":{"format":"value","value":s["cases"][k]["state"]}}
    return {**BASE,"instruction":"You are updating the customer service tracker from the handoff. Enter only one status. No tools.","kind":"desk-delivery","sequence":list(cases),"cases":cases}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=["register","readers"]);ap.add_argument("--source",type=Path);ap.add_argument("--batch",default="pilot");a=ap.parse_args()
    jobs=pairs(a.source) if a.mode=="register" else ((folder/("reader-"+a.batch+".json"),readers(folder,a.batch)) for folder in sorted(HERE.parent.glob("113[4-7]-*")))
    for p,s in jobs:
        if p.exists():assert read(p)==s
        else:write(p,s)
