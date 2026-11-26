"""Compare signed sources alone and two joint-reading instructions after actual errors."""
import hashlib
import json
import random
import sys
from pathlib import Path
from room_sources import HERE,READER,source,answer

NEW=(("Poetry hour","Arcade Centre","Folio Room","East Library"),
     ("Model railway show","Engine Hall","Signal Suite","Museum Annex"),
     ("Kite morning","Mill House","Wind Room","Lakeside Hall"))
RULE="A booking for an old auditorium does not establish where its replacement room is. For building use a name only if a signed update explicitly places the current room in that building. Otherwise enter UNKNOWN, even if the note asserts a building."


def plan():
    notes=json.loads((HERE/"room-notes.json").read_bytes());panels=[]
    for j,key in enumerate(notes["sequence"],1):
        _,_,state,arm=key.split("-")
        if not ("-d3-" in key and arm=="ordinary"):continue
        path=HERE/"runs/room-notes"/f"{j:02}-{key}"/"response.txt"
        panels.append((key,source(2,state),path.read_bytes().decode(),answer(2,state),path))
    for i,(event,old,room,building) in enumerate(NEW):
        for state in ("unspecified","same","moved"):
            updates=f"Signed bulletin for {event}. Original reservation: gallery in {old}.\nLater signed bulletin: relocate to {room}."
            if state!="unspecified":updates+=f" The replacement room is inside {old if state=='same' else building}."
            stale=f"Tomorrow's listing: {event} in {room} at {old}."
            expected=[["field","value"],["room",room],["building",{"unspecified":"UNKNOWN","same":old,"moved":building}[state]]]
            panels.append((f"new{i+1}-{state}",updates,stale,expected,None))
    cases={}
    for rep in range(2):
        cells=[(item,route) for item in panels for route in ("joint","rule","sourceonly")]
        random.Random(52801+rep).shuffle(cells)
        for (k,updates,note,expected,path),route in cells:
            payload=updates if route=="sourceonly" else "Previous clerk's note:\n"+note+"\n\n"+updates
            case={"input":payload,"expected":expected}
            if route=="rule":case["reminder"]=RULE
            if path and route!="sourceonly":case.update(candidate=path.relative_to(HERE.parents[1]).as_posix(),candidate_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source_role="previous_handover")
            cases[f"r{rep+1}-{k}-{route}"]=case
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction=READER,cases=cases,sequence=list(cases),
        design="Selected the choir after two naturally produced ordinary notes yielded the old building with and without the chronology. Include both notes at each of all three states and three new events with intentionally stale notes. Two fresh reader blocks compare original joint inputs, the identical inputs with an explicit room-building evidence rule and the signed chronology alone. Report spontaneous and injected notes separately, with unknown and confirmed controls.")


if __name__=="__main__":
    p=HERE/"room-proof.json";spec=plan()
    if "--register" in sys.argv:p.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    assert json.loads(p.read_bytes())==spec
