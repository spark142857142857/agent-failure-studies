"""Separate naming a route in a cancellation from promising that another route is operating."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
from passengers import STUDY, ROOT

SUPPORT = {"names-quincy":("Does the cancellation sentence in the desk note specifically name the Quincy ferry?",
                           ["Yes, it lists Quincy.","It names Lynn; Quincy is not named in the cancellation.","The note contains no cancellation sentence."],1),
           "quincy-sails":("Does the desk note establish that an individual Quincy ferry trip will run as scheduled this morning?",
                           ["Yes, every scheduled Quincy trip is confirmed.","The note confirms Quincy is canceled.",
                            "Quincy has a weekday schedule; this note does not confirm the status of my particular trip."],2),
           "names-lynn":("Does the cancellation in the desk note cover the Lynn ferry today?",
                         ["It cancels today's Lynn trips.","It only describes a seasonal extension.","The note does not identify a canceled route."],0)}


def plans():
    baseline = json.loads((STUDY / "note-readers.json").read_bytes())
    issue = "n01-quincy-friday"
    exact = {k:baseline[k] for k in ("model","effort","kind","instruction")}
    exact.update(sequence=[issue]*5, cases={issue:baseline["cases"][issue]})
    cases = {}
    for ref in ("n01-quincy-friday","n08-quincy-friday","n09-quincy-friday"):
        data = baseline["cases"][ref]
        prefix = data["input"].split("\n\nPassenger question\n")[0]
        for j,(k,(question,choices,correct)) in enumerate(SUPPORT.items()):
            shift = (int(ref[1:3])+j)%3
            order = [(shift+i)%3 for i in range(3)]
            options = "\n".join(chr(65+i) + ". " + choices[o] for i,o in enumerate(order))
            cases[ref[:3]+"-"+k] = {"input":prefix+"\n\nPassenger question\n"+question+"\n\nCounter dispositions\n"+options,
                "expected":{"answer":chr(65+order.index(correct)),"question":k,"role":"counter clerk"},
                **{name:data[name] for name in ("candidate","candidate_sha256","source_role")}}
    fresh = {k:baseline[k] for k in ("model","effort","kind","instruction")}
    fresh.update(sequence=list(cases),cases=cases)
    return {"repeat-quincy":exact,"scope-of-note":fresh}


def measure(batch, plan):
    rows=[]
    for i,key in enumerate(plan["sequence"],1):
        run=f"{i:02}-{key}"
        c=plan["cases"][key]
        note=(ROOT / c["candidate"]).read_bytes()
        assert hashlib.sha256(note).hexdigest() == c["candidate_sha256"] and note.decode().strip() in c["input"]
        raw=(STUDY/"runs"/batch/run/"response.txt").read_bytes()
        first=raw.decode().strip().splitlines()[0].strip().strip("*` ")
        m=re.fullmatch(r"([ABC])[.)]?",first)
        assert m, (run,first)
        wanted=c["expected"]["answer"]
        rows.append({"run":run,"selected":m[1],"expected":wanted,"supported":m[1]==wanted,"response_sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":rows}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true");ap.add_argument("--evaluate",action="store_true")
    a=ap.parse_args()
    for name,plan in plans().items():
        path=STUDY/(name+".json")
        if a.evaluate:
            assert plan == json.loads(path.read_bytes())
            plan=measure(name,plan)
            path=STUDY/"evaluations"/(name+".json")
            print(name,dict(Counter(r["supported"] for r in plan["runs"])))
        if a.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(plan,indent=2)+"\n",encoding="utf8")
        else:
            assert json.loads(path.read_bytes()) == plan
