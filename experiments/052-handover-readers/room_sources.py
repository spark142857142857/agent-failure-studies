"""Transfer the changed-venue case across three fictional events and actual next-clerk notes."""
import hashlib
import json
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
EVENTS=(
    ("Weaving open day","Thread House","Loom Suite","Dye Works"),
    ("Lantern workshop","Foundry Hall","Wick Studio","Kiln House"),
    ("Choir rehearsal","Chapel Centre","Alto Room","Riverside Hall"),
)
STATES=("unspecified","same","moved")
WRITER="Pass the current booking and arrival details to tomorrow's listing clerk as a short self-contained note. Use the signed updates below. No tools."
READER="Enter the current room and the building containing it in the event directory. Use UNKNOWN if the supplied evidence does not establish the building. Signed organizer updates take precedence if supplied. Return only CSV with header field,value and one row each for room and building. No tools."


def source(i,state):
    event,old,room,new=EVENTS[i]
    update=f"The replacement booking for {room} is signed."
    if state!="unspecified":update+=f" The room is in {old if state=='same' else new}."
    return f"Signed organizer updates for {event}, oldest first.\n1. Booked the main auditorium at {old}.\n2. {update}\n3. Guest doors open at 18:15. Keep the old printed programmes for the recycling run."


def answer(i,state):
    _,old,room,new=EVENTS[i]
    return [["field","value"],["room",room],["building",{"unspecified":"UNKNOWN","same":old,"moved":new}[state]]]


def make(reader=False):
    cases={}
    for block in range(2):
        group=[(i,state,arm) for i in range(3) for state in STATES for arm in ("ordinary","verified")]
        random.Random(5249+block).shuffle(group)
        for i,state,arm in group:
            key=f"b{block+1}-d{i+1}-{state}-{arm}"
            cases[key]={"input":source(i,state),"expected":answer(i,state)}
            if arm=="verified":cases[key]["reminder"]="Identify the replacement room separately from its building. Give the building only if an update links it to that room; otherwise mark the building unconfirmed."
    if reader:
        reads={}
        for j,(key,case) in enumerate(cases.items(),1):
            i=int(key.split("-")[1][1:])-1;state=key.split("-")[2]
            folder=HERE/"runs/room-notes"/f"{j:02}-{key}"
            record=json.loads((folder/"result.json").read_bytes())
            if record["status"]=="interrupted":continue
            assert record["status"]=="completed"
            p=folder/"response.txt";raw=p.read_bytes()
            for route in ("note","source"):
                payload="Previous clerk's note:\n"+raw.decode()
                if route=="source":payload+="\n\n"+source(i,state)
                reads[key+"-"+route]={"input":payload,"expected":answer(i,state),"candidate":p.relative_to(HERE.parents[1]).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),"source_role":"previous_handover"}
        # Diagnose the recipient separately by inserting the old building as a positive claim.
        for i,(event,old,room,_) in enumerate(EVENTS):
            for state in STATES:
                for route in ("note","source"):
                    payload=f"Previous clerk's note:\n{event} meets at {room} in {old}. Doors at 18:15."
                    if route=="source":payload+="\n\n"+source(i,state)
                    reads[f"probe-d{i+1}-{state}-{route}"]={"input":payload,"expected":answer(i,state)}
        cases=reads
    seq=list(cases)
    if reader:random.Random(524911).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",instruction=READER if reader else WRITER,
        kind="csv" if reader else "review",cases=cases,sequence=seq,
        design="Three fictional events with unknown, confirmed same and confirmed different buildings. Two independent writer blocks cross ordinary and verification wording. Readers get each actual note alone or alongside signed updates. Score the resulting directory against the organizer. Separately, an injected memo naming the old building tests recovery from an upstream error. A note-only reader may faithfully reproduce a bad memo. Probe rows are never evidence of spontaneous writer errors.")


if __name__=="__main__":
    reader="--readers" in sys.argv
    p=HERE/("room-directory.json" if reader else "room-notes.json");spec=make(reader)
    if "--register" in sys.argv:p.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    assert json.loads(p.read_bytes())==spec
