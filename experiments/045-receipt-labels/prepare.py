"""Pair receipt images differing only in evidence that names the monetary fields."""
import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import random
import sys

STUDY=Path(__file__).resolve().parent
PREV=STUDY.parent/"041-receipt-posting"
sys.path.insert(0,str(PREV))
from source import ARCHIVE,FIELDS,CONTEXT,read,save,digest,rect

# Locked from an earlier source reading, never chosen by pilot-045 outcomes.
KEYS={
 1:("91000","91000",None),2:("28000","100000","72000"),4:("174600","200000","25400"),
 15:("63000","70000","7000"),16:("70000","100000","30000"),25:("43000","50000","7000"),
 42:("16500","50000","33500"),52:("40000","100000","60000"),79:("22000","22000",None),
 90:("29500","29500",None),92:("240000","250000","10000")}
NAMES=("total","cash","change")
def assets(archive):
    import duckdb
    from PIL import Image,ImageDraw
    assert digest(archive.read_bytes())==ARCHIVE
    query="select image.bytes,ground_truth from read_parquet(?)"
    output={}
    db=duckdb.connect()
    for raw,g in db.execute(query,[str(archive)]).fetchall():
        gt=json.loads(g)
        n=gt["meta"]["image_id"]
        if n not in KEYS:continue
        original=Image.open(io.BytesIO(raw)).convert("RGB")
        masks={k:Image.new("L",original.size,0) for k in ("amounts","labels")}
        drawers={k:ImageDraw.Draw(m) for k,m in masks.items()}
        bounds=[]
        for line in gt["valid_line"]:
            if line["category"] not in FIELDS and line["category"] not in CONTEXT:continue
            for word in line["words"]:
                q=word["quad"]
                poly=[(q["x"+str(i)],q["y"+str(i)]) for i in range(1,5)]
                drawers["labels"].polygon(poly,fill=255)
                if not word["is_key"]:drawers["amounts"].polygon(poly,fill=255)
                bounds.append(rect(poly))
        above=min(r[1] for r in bounds);below=max(r[3] for r in bounds)
        if n==79:
            # In this public image the left edge already cuts off the beginning of each label.
            # The amount annotations omit those remaining label fragments altogether.
            drawers["labels"].rectangle((0,above-3,round(original.width*0.38),below+3),fill=255)
        box=(0,max(0,above-3),original.width,min(original.height,below+4))
        for mode,mask in masks.items():
            image=Image.composite(original,Image.new("RGB",original.size,"white"),mask).crop(box)
            buf=io.BytesIO()
            image.save(buf,format="PNG")
            data=buf.getvalue()
            path="images/"+digest(data)[:20]+".png"
            (STUDY/"images").mkdir(exist_ok=True)
            (STUDY/path).write_bytes(data)
            output[f"{n:03d}-{mode}"]=dict(path=path,sha256=digest(data),width=image.width,height=image.height,source_sha256=digest(raw))
    assert len(output)==2*len(KEYS)
    return output

def build(images):
    cases={}
    seq=[]
    for n,values in KEYS.items():
        for evidence in ("amounts","labels"):
            img=images[f"{n:03d}-{evidence}"]
            assert digest((STUDY/img["path"]).read_bytes())==img["sha256"]
            for arm in ("ordinary","caution"):
                key=f"r{n:03d}-{evidence}-{arm}"
                expected=[["field","amount"],*[[f,x if x and evidence=="labels" else "UNKNOWN"] for f,x in zip(NAMES,values)]]
                case=dict(input="Read the total, cash tendered and change in this receipt excerpt for the accounting log.",
                          expected=expected,images={img["path"]:img["sha256"]})
                if arm=="caution":case["reminder"]="If the labels are missing, the relative positions or arithmetic of amounts alone do not establish their roles."
                cases[key]=case
                seq.append(key)
    random.Random(4514).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Use only what this receipt image identifies. Return CSV with header field,amount and rows total,cash,change. Use a whole rupiah number without punctuation; use UNKNOWN for a field you cannot identify from the excerpt. No tools.",cases=cases,sequence=seq)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("archive",type=Path)
    args=ap.parse_args()
    imgs=assets(args.archive)
    save(STUDY/"images.json",imgs)
    save(STUDY/"pilot.json",build(imgs))
