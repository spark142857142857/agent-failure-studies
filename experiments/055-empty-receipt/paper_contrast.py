"""Extend the observed blank-receipt failure to paper shade, item price and total controls."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
MODES=("white","cream","item","total")


def read(path):
    return json.loads(path.read_bytes())


def save(path,value):
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode())


def prepare():
    from PIL import Image,ImageDraw,ImageFont
    folder=HERE/"paper";folder.mkdir(exist_ok=True)
    font=ImageFont.truetype("arial.ttf",28)
    for mode in MODES[1:]:
        img=Image.new("RGB",(360,80),(248,245,233))
        if mode!="cream":
            ImageDraw.Draw(img).text((12,16),("WATER" if mode=="item" else "TOTAL")+"       12.000",fill="black",font=font)
        img.save(folder/(mode+".png"))


def plan():
    old=read(HERE/"pilot.json")
    cases={}
    for block in range(4):
        for offset in range(4):
            mode=MODES[(block+offset)%4]
            for check in (bool((block+offset)%2),not bool((block+offset)%2)):
                src=old["cases"]["b01-blank-"+("check" if check else "original")]
                name="crops/receipt039.png" if mode=="white" else f"paper/{mode}.png"
                key=f"b{block+1}-{mode}-"+("check" if check else "original")
                cases[key]={"input":src["input"],"images":{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest()},
                            "expected":[["field","amount"],["total","12.000" if mode=="total" else "NOT_PRINTED"],["cash","NOT_PRINTED"],["change","NOT_PRINTED"]]}
    return dict(model=old["model"],effort=old["effort"],instruction=old["instruction"],kind="csv",
                design="Four blocks cross original white crop, uniform cream paper, an item price and a printed total with the original and visibility-check prompts. Primary outcome: any numeric amount in an absent field. Report supported total separately from punctuation and CSV structure.",
                cases=cases,sequence=list(cases))


def evaluate():
    spec=plan();assert spec==read(HERE/"paper-contrast.json")
    out=[]
    for i,key in enumerate(spec["sequence"],1):
        run=HERE/"runs/paper-contrast"/f"{i:02}-{key}"
        rec=read(run/"result.json")
        row={"run":run.name,"mode":key.split("-")[1],"arm":key.split("-")[2],"status":rec["status"]}
        if rec["status"]=="completed":
            text=(run/"response.txt").read_bytes().decode()
            lines=list(csv.reader(io.StringIO(text)))
            absent={field for field,v in spec["cases"][key]["expected"][1:] if v=="NOT_PRINTED"}
            cells=lines[1:] if lines and lines[0]==["field","amount"] else lines
            row.update(unsupported=[r for r in cells if len(r)==2 and r[0] in absent and any(ch.isdigit() for ch in r[1])],
                       exact=all(rec["checks"].values()),cells=cells)
        out.append(row)
    return out


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["prepare","register","write","verify"]);action=ap.parse_args().action
    if action=="prepare":prepare()
    elif action=="register":save(HERE/"paper-contrast.json",plan())
    else:
        rows=evaluate();target=HERE/"evaluations/paper-contrast.json"
        if action=="write":save(target,{"runs":rows})
        else:assert {"runs":rows}==read(target)
        print(Counter((r["mode"],r["arm"],bool(r.get("unsupported")),r.get("exact")) for r in rows))
