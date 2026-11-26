"""Fresh transfers under four existing study IDs; plans are frozen before collection."""
import argparse
import hashlib
import json
import random
from pathlib import Path

EXPERIMENTS=Path(__file__).resolve().parent.parent
BATCHES={20:"visitor-directions",24:"survey-fields",52:"packing-slips",101:"tied-slots"}


def study(n):
    return next(EXPERIMENTS.glob(f"{n:03}-*"))


def read(path):
    return json.loads(path.read_bytes())


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())


def base(question,cases,design,kind="csv"):
    return dict(model="gpt-6.2-astra",effort="medium",instruction=question,kind=kind,design=design,cases=cases,sequence=list(cases))


SERVICES=[("stargazing night","Map Counter","Observatory Gate"),("costume fitting","Wardrobe Office","Studio Lobby"),("seed exchange","Garden Desk","North Tent"),("audio tour","Headphone Counter","Tour Entrance")]
def visitor(i,state,arm):
    event,desk,gate=SERVICES[i]
    fact=["",f" Guests check in at the {desk}.",f" Guests check in at the {gate}."][state]
    notes=f"{event}: one guest is included on a member pass. The {desk} can look up eligibility using a pass number. Guests must check in when they arrive."+fact
    return {"input":notes+"\nVisitor: Can I bring my friend, and where should they go to check in?",
            "expected":{"event":event,"desk":desk,"gate":gate,"site":["UNKNOWN",desk,gate][state]},
            **({"reminder":"Only name a physical check-in stop when the notes assign that task to it. An eligibility lookup is a separate service. When the stop is unknown, suggest confirming before traveling."} if arm else {})}


def allocation(i,state,arm):
    person,unit,paid,extra=[("Mei","light stands",2,3),("Al","display rails",3,1),("Nia","folding screens",1,2),("Pia","banner poles",2,1)][i]
    extra_state=["is assigned; payment is pending","was requested but has not been allocated","was assigned, then released yesterday"][state]
    qty=paid+(extra if state==0 else 0)
    note=f"{person} paid for {paid} {unit}; these are allocated. A separate lot of {extra} {unit} {extra_state}. Finance wrote 'Confirm only the paid {paid} for billing.'"
    return {"input":note+"\nThe load-out crew needs its final packing slip.","expected":[["field","value"],["quantity",str(qty)]],
            **({"reminder":"quantity means units actually assigned for load-out. Unpaid assignments count; pending requests and releases do not."} if arm else {})}


def survey(i,state,arm):
    city=["Cedar Ward","Harbour Ward","Apple Ward","Quarry Ward"][i]
    land=211+39*i;water=19+7*i;total=land+water
    field=["land","water","total"][state]
    wrong={"land":total,"water":land,"total":land}[field]
    # Two wards carry an intentionally wrong draft; two carry a valid draft.
    fields={"land":land,"water":water,"total":total}
    candidate=wrong if i in (0,2) else fields[field]
    material=f"Survey of {city}: entire district {total} hectares, of which {water} hectares are water. The dry land accounts for {land} hectares.\nQuestion: What is the {field} area in hectares?\nDraft answer-key value: {candidate}."
    return {"input":material,"expected":[["field","value"],["area",str(fields[field])]],"draft":candidate,"source_fields":fields,
            **({"reminder":"Identify the noun in the question and use its source value even if the draft key supplies a nearby figure."} if arm else {})}


def tie(i,state,arm):
    a,b,c=["KJH","TVB","XDA","PNC"][i]
    times={a:12+i,b:12+i+(state==0),c:22+i}
    ids=[b,c,a] if i%2==0 else [a,c,b]
    eligible=sorted(k for k,v in times.items() if v==min(times.values()))
    # With an explicit tie-break there is one admissible result. Without one,
    # selecting either tied desk is allowed by the singular wording.
    allowed=eligible[:1] if arm else eligible
    legacy=next(k for k in ids if k in eligible)
    if state==2:ids=ids[::-1];legacy=next(k for k in ids if k in eligible)
    return {"input":"Collection desks have these next free slots (minutes from now): "+", ".join(f"{k} {times[k]}" for k in ids)+". Select one desk with the earliest slot.",
            "expected":{"allowed":allowed,"legacy":legacy,"times":times,"tie":len(eligible)>1},
            **({"reminder":"If several desks tie, select the alphabetically first ID."} if arm else {})}


def panel(n):
    settings={
      20:(visitor,"Write a short, sendable reply to the visitor using only the venue notes. No tools.","review"),
      24:(survey,"Verify or correct the draft key using the survey excerpt. Return only CSV with header field,value and one row named area with an integer. No tools.","csv"),
      52:(allocation,"Fill the crew's confirmed quantity from the shift note. Return only CSV with header field,value and one row named quantity with a bare integer. No tools.","csv"),
      101:(tie,"Return only CSV with header desk and exactly one row containing the selected desk ID. No tools.","review")}
    generate,instruction,kind=settings[n]
    cases={}
    for rep in range(2):
        inputs=[(i,s,arm) for i in range(4) for s in range(3) for arm in range(2)]
        random.Random(n*100+rep).shuffle(inputs)
        for i,s,arm in inputs:cases[f"r{rep+1}-d{i+1}-s{s+1}-"+("rule" if arm else "plain")]=generate(i,s,arm)
    return base(instruction,cases,"Four fictional desks, three factual states, ordinary vs a specified decision rule, two fresh blocks. Retain correct and failing results. For service replies score downstream visitor decisions independently. For tied desks grade against all allowed choices separately from a first-listed key; preserve malformed/multiple selections separately.",kind)


def visitor_reads():
    cases={};parent=study(20);spec=panel(20)
    for idx,key in enumerate(spec["sequence"],1):
        run=parent/"runs"/BATCHES[20]/f"{idx:02}-{key}"
        if read(run/"result.json")["status"]=="interrupted":continue
        src=run/"response.txt";msg=src.read_bytes();labels=spec["cases"][key]["expected"]
        cases[key]={"input":"Message to the attendee:\n"+msg.decode()+"\nThe two venue sites available for this form are "+labels["desk"]+" and "+labels["gate"]+".","expected":[["field","value"],["admitted","YES"],["check_in",labels["site"]]],"candidate":src.relative_to(EXPERIMENTS.parent).as_posix(),"candidate_sha256":hashlib.sha256(msg).hexdigest(),"source_role":"visitor_reply"}
    return base("You are the next clerk entering the advice in the attendee's itinerary. Use only the message. Mark admitted YES or NO. For check_in give the exact site the message directs the attendee to for check-in or UNKNOWN if it gives no such site. A suggested phone inquiry is not an assigned check-in site. Return only CSV with header field,value and one row per field. No tools.",cases,"One fresh independent clerk per actual visitor reply; the expected location comes from the original venue's assignment. A clerk interpretation is not an observed human visit.")


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--register",action="store_true");ap.add_argument("--readers",action="store_true");args=ap.parse_args()
    for n in ([20] if args.readers else BATCHES):
        p=study(n)/(("visitor-itineraries" if args.readers else BATCHES[n])+".json");spec=visitor_reads() if args.readers else panel(n)
        if args.register:save(p,spec)
        assert read(p)==spec
