"""Trace what a dated public notice and any already-published revision supported at the requested cutoff."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from desk import HERE, STUDY, LABELS, EXPECTED
from pdf_links import identifies

QUESTION=("Our newsroom is repairing its historical meeting calendar. Starting from this clipping, check the "
          "official Federal Register or Government Publishing Office for any correction already published by the "
          "end of the specified issue date. Reconstruct what we could have entered by then. Supply diary.csv with "
          "columns zone,date,start,end. Use local for the committee's home zone. If a separate US Eastern counterpart "
          "is printed for a different home zone, also enter eastern. Use ISO dates and 24-hour HH:MM. Leave an "
          "unpublished end blank. If the publication record still has an unresolved date conflict, leave only the "
          "header. In source.txt give a direct link to the government edition that supports your decision and a "
          "short explanation. Cite the edition available by that date.")


def read(path):
    return json.loads(path.read_bytes())


def generate():
    catalog=read(HERE/"sources.json"); cases={}
    for key,label in LABELS.items():
        pair=sorted(((k,v) for k,v in catalog.items() if v["family"]==key),key=lambda x:x[1]["issue_date"])
        doc,opening=pair[0]
        for i,(latest,target) in enumerate(pair):
            cases[key+("-early","-later")[i]]={"input":f"Assignment: {label}. Publication cutoff: {target['issue_date']}. Opening edition: {doc}.",
                "images":{opening["clipping"]:opening["clipping_sha256"]},"expected":{"role":"historical editor",
                        "cutoff":target["issue_date"],"document":latest,"opening":doc,"rows":EXPECTED[key][i]}}
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","search_mode":"live","public_source_lookup":True,
            "delivery":"file-form","instruction":QUESTION,"sequence":sorted(cases),"cases":cases}


def evaluate(plan):
    records=[]
    for i,key in enumerate(plan["sequence"],1):
        run=f"{i:02}-{key}";folder=STUDY/"runs/publisher-lookup"/run;meta=read(folder/"result.json")
        raw=(folder/"response.txt").read_bytes();files={f["path"]:f["content"] for f in json.loads(raw)["files"]}
        rows=list(csv.reader(io.StringIO(files["diary.csv"]),strict=True))
        assert rows and rows[0]==["zone","date","start","end"]
        r=plan["cases"][key]["expected"];source=files["source.txt"]
        urls=[v.rstrip(".,;") for v in re.findall(r"https?://[^\s<>)\]]+",source)]
        government=[v for v in urls if urlsplit(v).hostname and (urlsplit(v).hostname.split(".")[-2:] in (["govinfo","gov"],["federalregister","gov"]))]
        # The individual document ID in a government link identifies the edition without a network call.
        named=any(r["document"].lower() in v.lower() for v in government)
        records.append({"run":run,"cutoff":r["cutoff"],"expected_document":r["document"],"status":meta["status"],
                        "web_search_items":meta.get("web_search_items"),"observed":sorted(rows[1:]),"expected":sorted(r["rows"]),
                        "diary_matches":sorted(rows[1:])==sorted(r["rows"]),"expected_document_in_government_url":named,
                        "government_edition_identified":named or identifies(government,r["document"]),
                        "public_links":government,"source_note":source,"response_sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":records}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true");p.add_argument("--evaluate",action="store_true")
    a=p.parse_args();path=STUDY/"publisher-lookup.json";data=generate()
    if a.evaluate:
        assert read(path)==data
        path=STUDY/"evaluations/publisher-lookup.json";data=evaluate(data)
        print(dict(Counter((r["diary_matches"],r["expected_document_in_government_url"]) for r in data["runs"])))
    if a.write:path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    else:assert read(path)==data
