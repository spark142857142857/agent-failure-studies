"""Deliver titles from a literal catalog field or from an HTML text node."""
import html
import json
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCES=("Café &amp; Thé","Étage &#38; Accueil","Lumière &amp;amp; Son","Été &lt;Nord&gt;")


def plan():
    old=json.loads((HERE/"delivery.json").read_bytes())
    instructions={x["expected"]["delivery"]:x["instruction_override"] for x in old["cases"].values()}
    cases={}
    for block in range(2):
        conditions=[(i,mode,route) for i in range(4) for mode in ("literal","html") for route in instructions]
        random.Random(9100+block).shuffle(conditions)
        for i,mode,route in conditions:
            raw=SOURCES[i]
            source=("Plain-text title field. Its literal characters are the title, including punctuation." if mode=="literal"
                    else "HTML source of one text node. Use the title displayed after exactly one HTML parse.")
            title=raw if mode=="literal" else html.unescape(raw)
            body="Collect the programme at the desk."
            key=f"b{block+1}-s{i+1}-{mode}-{route}"
            cases[key]={"input":source+"\nField: "+raw+"\nPlain text body (exact): "+body,
                        "instruction_override":instructions[route],"expected":{"subject":title,"body":body,"delivery":route}}
    return {"model":old["model"],"effort":old["effort"],"kind":old["kind"],"instruction":old["instruction"],
            "design":"Two fresh blocks cross four identical source strings with literal field vs HTML text-node interpretation and raw mail vs a structured composer. The parsed title and body in the complete delivery are primary. Reopen the mail and compare the title in Python email and Git mailinfo independently.",
            "cases":cases,"sequence":list(cases)}


def repeat_plan():
    previous=plan()
    cases={}
    for block in range(4):
        conditions=[(route,field) for route in ("direct","composer") for field in ("label","object")]
        random.Random(9160+block).shuffle(conditions)
        for route,field in conditions:
            original=previous["cases"]["b1-s1-html-"+route]
            material=original["input"]
            if field=="object":
                material=material.replace("Field: "+SOURCES[0],json.dumps({"field":SOURCES[0]},ensure_ascii=False))
            cases[f"b{block+1}-{route}-{field}"]={**original,"input":material}
    return {**previous,"cases":cases,"sequence":list(cases),
            "design":"After the Field: prefix appeared in a decoded title, repeat the exact original input and its matched structured-composer route. Cross both with a JSON boundary around the same source field. Four fresh blocks; compare decoded subjects and whole delivery, preserving any different failure."}


if __name__=="__main__":
    repeat="--repeat" in sys.argv
    spec=repeat_plan() if repeat else plan()
    path=HERE/("title-repeat.json" if repeat else "title-source.json")
    if "--register" in sys.argv:path.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    assert spec==json.loads(path.read_bytes())
