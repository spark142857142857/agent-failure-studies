"""Re-test the visibility reminder on low-contrast derivatives of the archived CORD crops."""
import argparse
import csv
import hashlib
import io
import random
import re
from collections import Counter
from paper_contrast import HERE,read,save

SOURCES=("single","complete","merchandise","blank")
LEVELS=("original","low","verylow")


def design(prepare=False):
    pilot=read(HERE/"pilot.json")
    manifest={}
    for s,source in enumerate(SOURCES):
        base=pilot["cases"][f"b01-{source}-original"]
        original=next(iter(base["images"]))
        for i,level in enumerate(LEVELS):
            name=original if i==0 else f"faded-inputs/{s*3+i+17:03}.png"
            target=HERE/name
            if prepare and i:
                from PIL import Image
                with Image.open(HERE/original) as image:
                    # Map black to 243 or 252 and white to 255, rounding to nearest.
                    span=(12,3)[i-1]
                    faded=image.convert("L").point([255-((255-v)*span+127)//255 for v in range(256)])
                    target.parent.mkdir(exist_ok=True)
                    faded.save(target)
            manifest[source,level]=(name,hashlib.sha256(target.read_bytes()).hexdigest())
    cases={}
    for block in range(1,4):
        conditions=[(s,l,a) for s in SOURCES for l in LEVELS for a in ("original","check")]
        random.Random(55000+block).shuffle(conditions)
        for source,level,arm in conditions:
            key=f"b{block}-{source}-{level}-{arm}"
            path,digest=manifest[source,level]
            base=pilot["cases"][f"b01-{source}-{arm}"]
            cases[key]={**base,"images":{path:digest}}
    return {**{k:pilot[k] for k in ("model","effort","instruction","kind")},"cases":cases,"sequence":list(cases),
            "design":"Three independently shuffled blocks of four archived CORD excerpts (one total, three payment fields, merchandise only, blank), three presentations (source, grayscale with 12 or 3 intensity levels of maximum contrast on white), and the original or field-visibility reminder. Same source layout and printed values. Check invented amounts in absent fields, missing and wrong printed amounts, then punctuation and CSV structure. For a blank source the two faded encodings are identical negative controls. Denominators are completed requests, repeated crops are not independent receipts."}


def amount(text):
    if not re.fullmatch(r"[0-9]+(?:[., ][0-9]+)*",text):return None
    return int(re.sub(r"[., ]","",text))


def evaluate(plan,batch="faded-print"):
    rows=[]
    for i,key in enumerate(plan["sequence"],1):
        folder=HERE/"runs"/batch/f"{i:02}-{key}"
        rec=read(folder/"result.json")
        _,source,level,arm=key.split("-")
        row={"run":folder.name,"source":source,"level":level,"arm":arm,"status":rec["status"]}
        if rec["status"]=="completed":
            rows_in=list(csv.reader(io.StringIO((folder/"response.txt").read_bytes().decode())))
            fields=dict(plan["cases"][key]["expected"][1:])
            saved={k:[r[1] for r in rows_in if len(r)==2 and r[0]==k] for k in fields}
            absent=[k for k,v in fields.items() if v=="NOT_PRINTED"]
            printed=[k for k in fields if k not in absent]
            unsupported=[k for k in absent if any(re.search(r"[0-9]",v) for v in saved[k])]
            missing=[k for k in printed if not any(amount(v) is not None for v in saved[k])]
            wrong=[k for k in printed if k not in missing and [amount(v) for v in saved[k]]!=[amount(fields[k])]]
            numeric_ok=not (unsupported or missing or wrong) and all(saved[k]==["NOT_PRINTED"] for k in absent)
            row.update(saved=saved,unsupported=unsupported,missing=missing,wrong=wrong,numeric_ok=numeric_ok,exact=all(rec["checks"].values()))
        rows.append(row)
    return {"runs":rows}


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("action",choices=["register","write","verify"]);action=parser.parse_args().action
    spec=design(action=="register");protocol=HERE/"faded-print.json"
    if action=="register":save(protocol,spec)
    else:
        assert read(protocol)==spec
        evaluation=evaluate(spec);target=HERE/"evaluations/faded-print.json"
        if action=="write":save(target,evaluation)
        else:assert read(target)==evaluation
        print(Counter(r["status"] for r in evaluation["runs"]))
