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


if __name__=="__main__":
    spec=plan();path=HERE/"title-source.json"
    if "--register" in sys.argv:path.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    assert spec==json.loads(path.read_bytes())
