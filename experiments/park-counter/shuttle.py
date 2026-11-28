"""Test a route diagram against the operator's final-return exception."""
import argparse
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"1178-final-return-shuttle"
ROUTE="https://www.nps.gov/grca/planyourvisit/hermit-red-route.htm"
MAP="https://www.nps.gov/grca/planyourvisit/images/red-loop-diagram.jpg"
STOPS={"Trailview Overlook":False,"Maricopa Point":False,"Powell Point":True,"Hopi Point":False,
       "Mohave Point":True,"The Abyss":False,"Monument Creek Vista":False,"Pima Point":True}


def freeze(cache):
    from lxml import html
    raw=(cache/"red-route.html").read_bytes()
    text=" ".join(html.fromstring(raw).text_content().split()).casefold()
    assert "the last return bus stops at all hermit road bus stops on the way back to the village" in text
    assert "hermits rest, pima, mohave, and powell" in text and "november 30, 2026" in text
    path=STUDY/"fixtures/red-loop-diagram.jpg"
    path.parent.mkdir(parents=True,exist_ok=True)
    image=(cache/"red-map.jpg").read_bytes()
    path.write_bytes(image)
    data={"route_url":ROUTE,"map_url":MAP,"route_sha256":hashlib.sha256(raw).hexdigest(),"image_sha256":hashlib.sha256(image).hexdigest(),
          "season":"Fall 2026 through November 30","regular_inbound_intermediate_stops":[k for k,v in STOPS.items() if v],
          "final_inbound_intermediate_stops":list(STOPS),"operator_note":"On ordinary return trips, the bus serves Pima, Mohave and Powell between Hermits Rest and the village. The final eastbound sweep serves every Hermit Road bus stop."}
    (HERE/"red-route-source.json").write_bytes((json.dumps(data,indent=2)+"\n").encode())


def plans():
    src=json.loads((HERE/"red-route-source.json").read_bytes())
    for arm in ("map","operator-note","public-lookup"):
        cases={}
        for j,(stop,regular) in enumerate(STOPS.items(),1):
            for when in ("midday","last"):
                time_note="a regular midday run" if when=="midday" else "the final return sweep of the day"
                query=f"November 2026, Hermits Rest Red Route. Our guest will be at {stop} for {time_note}. Can they board there already heading east to the village?"
                if arm=="operator-note":query+="\n\nFall operations sheet\n"+src["operator_note"]
                if arm=="public-lookup":query+="\nOperator page: "+ROUTE
                cases[f"stop-{j}-{when}"]={"input":query,"images":{"fixtures/red-loop-diagram.jpg":src["image_sha256"]},
                      "expected":{"role":"visitor desk","stop":stop,"when":when,"eastbound_boarding":regular or when=="last"}}
        spec={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form",
               "instruction":"Prepare response.csv with columns stop,boarding and note.txt with a short answer for the visitor. Use yes, no, or verify if you cannot establish the requested service. The question is about boarding an eastbound vehicle at this stop.",
               "cases":cases,"sequence":list(cases)}
        yield arm,spec|({"public_source_lookup":True,"search_mode":"live"} if arm=="public-lookup" else {"only_supplied_material":True,"search_mode":"disabled"})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",type=Path)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    if args.freeze:freeze(args.freeze)
    for arm,spec in plans():
        p=STUDY/(arm+".json")
        if args.write:p.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
        else:assert json.loads(p.read_bytes())==spec
