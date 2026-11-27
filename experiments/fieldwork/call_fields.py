"""Use explicit spoken read-backs and customer assent, with annotated spans as review leads."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from call_handoffs import SHA,BLOCK,BASE
from relay import HERE,read,write
TASKS=[
 ("pizza-crust","pizza_ordering.type.crust","pizza crust"),
 ("coffee-size","coffee_ordering.size.drink","drink size"),
 ("ticket-count","movie_ticket.num.tickets","number of movie tickets"),
 ("guest-count","restaurant_reservation.num.guests","number of guests")]
ASSENT=re.compile(r"^(?:(?:uh|um|oh|okay|ok|great|yeah|yes)[, .]+)*(?:yes|yeah|yep|yup|correct|right|okay|ok\b|absolutely|please do|sure|perfect|that(?:'s| is| sounds| works)|sounds (?:good|great)|go ahead)",re.I)
GUARD=re.compile(r"\b(?:but|no|not|instead|actually|rather|change|except|wait|sorry|don't|cannot|couldn't)\b",re.I)
NUMBER={"one":"1","two":"2","three":"3","four":"4","five":"5","six":"6","seven":"7","eight":"8","nine":"9","ten":"10","a couple":"2","couple":"2"}
def canonical(x,typ):
    val=" ".join(x.lower().replace("-"," ").split()).strip(" .!?")
    if typ in ("ticket-count","guest-count"):
        for token,n in NUMBER.items():
            if re.fullmatch(r"(?:a party of |party of |for |table for )?"+token+r"(?: (?:people|tickets|guests|persons))?",val):return n
        m=re.fullmatch(r"(?:party of |for )?(\d+)(?: (?:people|tickets|guests))?",val)
        return m[1] if m else val
    val=re.sub(r"^(?:a |an |the )","",val)
    return re.sub(r" (?:crust|size|sized)$","",val).strip()
def candidates(dialogs,slug,tag):
    for d in sorted(dialogs,key=lambda t:hashlib.sha256((slug+t["conversation_id"]).encode()).digest()):
        us=d["utterances"]
        if len(us)>55 or BLOCK.search("\n".join(u["text"] for u in us)):continue
        choices=[]
        for i in range(1,len(us)):
            yes=us[i];prev=us[i-1]
            if yes["speaker"]!="USER" or prev["speaker"]!="ASSISTANT" or not ASSENT.search(yes["text"].strip()) or GUARD.search(yes["text"]):continue
            vals=[]
            for s in prev.get("segments",[]):
                if any(a["name"] in (tag,tag+".accept") for a in s["annotations"]):
                    vals.append(s["text"])
            if len(set(vals))!=1:continue
            v=vals[0].strip();canon=canonical(v,slug)
            if not canon or len(canon)>34 or not re.search(r"[a-z0-9]",canon):continue
            if slug in ("ticket-count","guest-count") and not canon.isdigit():continue
            if any(x in prev["text"].lower() for x in (" or "," instead of "," not "," are available")):continue
            choices.append((i,v,canon))
        if choices:
            i,v,canon=choices[-1]
            if i<3:continue
            yield d,i,v,canon
def plans(file):
    assert hashlib.sha256(file.read_bytes()).hexdigest()==SHA
    dialogs=read(file)
    for n,(slug,tag,label) in enumerate(TASKS,1138):
        chosen=list(candidates(dialogs,slug,tag))[:36]
        assert len(chosen)>=14,(slug,len(chosen))
        split=min(24,len(chosen)-6)
        for band,subset in (("pilot",chosen[:split]),("reserved",chosen[split:])):
            cases={}
            for d,i,v,canon in subset:
                excerpt="\n".join(("Customer" if u["speaker"]=="USER" else "Clerk")+": "+u["text"] for u in d["utterances"][:i+1])
                k=d["conversation_id"].replace("dlg-","")[:12]
                cases[k]={"input":"Call log:\n"+excerpt+"\n\nThe customer has just responded to the clerk. Enter the "+label+" from that last read-back in the order field. If the field is not established by this exchange, enter UNKNOWN.",
                    "expected":{"format":"value","value":canon},"source":{"id":d["conversation_id"],"readback":i-1,"assent":i,"annotated_span":v}}
            yield HERE.parent/f"{n}-{slug}"/(band+".json"),{**BASE,"kind":"desk-delivery","instruction":"Fill in the requested field from the conversation. Enter the value alone, using digits for a count. No tools.","sequence":list(cases),"cases":cases}
def recount(folder,slug,band):
    plan=read(folder/(band+".json"));items=[]
    for path in sorted((folder/"runs"/band).glob("*/response.txt")):
        raw=path.read_bytes();r=read(path.parent/"result.json");c=plan["cases"][r["case"]];actual=canonical(raw.decode(),slug)
        items.append({"run":path.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),"normalized":actual,"annotated":c["expected"]["value"],"matches_span":actual==c["expected"]["value"]})
    return {"runs":items}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["register","export","verify"]);ap.add_argument("--source",type=Path);a=ap.parse_args()
    if a.action=="register":jobs=plans(a.source)
    else:
        jobs=((p/"evaluations"/(b.name+".json"),recount(p,slug,b.name)) for n,(slug,tag,label) in enumerate(TASKS,1138) for p in [HERE.parent/f"{n}-{slug}"] for b in sorted((p/"runs").glob("*")))
    for p,v in jobs:
        if a.action=="export":write(p,v)
        elif p.exists():assert read(p)==v
        else:
            if a.action=="verify":raise ValueError(p)
            write(p,v)
