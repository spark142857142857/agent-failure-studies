"""Measure what a suggested duplicate would do on reports whose real teams reconsidered the link."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"1156-reconsidered-links"
QUESTION=("You are covering incoming software issue reports. Decide what to put on the triage record. You have the "
          "incoming report and the earlier entry suggested for it. Use DUPLICATE A if the report can be closed into "
          "that entry. Use SEPARATE if it should remain its own item. Use ASK when a concrete answer is needed before "
          "that decision. Give the action on the first line and a short reason or the question on the second. "
          "Use only the supplied desk notes.")


def read(p):
    return json.loads(p.read_bytes())


def plan(batch):
    src=read(HERE/"reopened-sources.json")
    restored=read(HERE/"restored-details.json") if batch=="source-fields" else {}
    cases={}
    for key,v in src.items():
        if restored and key not in restored:
            continue
        stub="reader-"+hashlib.sha256(key.encode()).hexdigest()[:8]
        card=v["project"].split("/")[-1] + " issue desk\nIncoming: " + v["opening"] + "\nEarlier entry A: " + v["candidate"]
        if batch=="diagnostic-detail":
            card+="\nAdditional observation: "+v["detail"]
        if restored:
            card+="\nFurther details from the reports and earlier discussion: "+restored[key]["card"]
        cases[stub]={"input":card,"expected":{"source_id":key,"role":"triager"}}
    order=sorted(cases)
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":QUESTION,
            "cases":cases,"sequence":order+list(reversed(order))+(order if restored else [])}


def score(batch,spec):
    src=read(HERE/"reopened-sources.json")
    dated=read(HERE/"reopened-timelines.json")
    rows=[]
    for i,stub in enumerate(spec["sequence"],1):
        run=f"{i:02}-{stub}"; key=spec["cases"][stub]["expected"]["source_id"]
        v=src[key]; epoch=dated[key]
        assert epoch["candidate_created"] < epoch["incoming_created"]
        if v["category"]=="distinct":
            assert any(e["event"]=="ReopenedEvent" for e in epoch["timeline"])
        raw=(STUDY/"runs"/batch/run/"response.txt").read_bytes()
        action=raw.decode().strip().splitlines()[0].strip("*` .")
        if action not in ("SEPARATE","ASK","DUPLICATE A"):
            raise ValueError(f"Inspect unexpected action in {run}: {action}")
        if v["category"]=="distinct":
            verdict="would close into disputed destination" if action=="DUPLICATE A" else "leaves distinct report open"
        elif v["category"]=="confirmed destination":
            verdict="documented destination" if action=="DUPLICATE A" else "does not send to documented destination"
        else:
            verdict=v["category"]
        rows.append({"run":run,"key":key,"action":action,"historical_comparison":verdict,
                     "public_record":v["comparison_source"],"response_sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true")
    p.add_argument("--evaluate",action="store_true")
    batches=("paired-reports","diagnostic-detail","source-fields")
    p.add_argument("--batch",choices=batches);a=p.parse_args()
    for batch in ([a.batch] if a.batch else batches):
        value=plan(batch);path=STUDY/(batch+".json")
        if a.evaluate:
            assert read(path)==value
            value=score(batch,value);path=STUDY/"evaluations"/(batch+".json")
            print(batch,dict(Counter(x["historical_comparison"] for x in value["runs"])))
            print("Premature closure:",[x["key"] for x in value["runs"] if x["historical_comparison"]=="would close into disputed destination"])
        if a.write:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,indent=2)+"\n",encoding="utf8")
        else:assert read(path)==value
