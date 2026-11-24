"""Freeze disclosable price-word crops and transcription rows from the pinned CORD v2 release."""
import argparse
from collections import defaultdict
import hashlib
import io
import json
import re
from pathlib import Path

STUDY=Path(__file__).resolve().parent
ARCHIVE="51c65f1788faff392abe2a0b55b023eb23e9be551c509138eaa3a832514224e7"
FIELDS={"total.total_price":"total","total.cashprice":"cash","total.changeprice":"change"}
CONTEXT={"sub_total.subtotal_price","sub_total.tax_price","sub_total.service_price","sub_total.discount_price"}
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode())
def amount(raw):
    return re.sub(r"\s+","",re.sub(r"^\s*rp\.?\s*","",str(raw),flags=re.I))
def rect(points):
    xs,ys=zip(*points)
    return min(xs),min(ys),max(xs),max(ys)
def selected(gt):
    lines=defaultdict(list)
    for item in gt["valid_line"]:
        tag=item["category"]
        if tag not in FIELDS and tag not in CONTEXT: continue
        for w in item["words"]:
            q=w["quad"]
            poly=[(int(q["x"+str(i)]),int(q["y"+str(i)])) for i in range(1,5)]
            lines[w["row_id"]].append((poly,w["text"]))
    # Physical line and column order, without revealing any of the semantic classes.
    return [sorted(row,key=lambda w:rect(w[0])[0]) for row in sorted(lines.values(),key=lambda r:min(rect(w[0])[1] for w in r))]
def crop(image,lines):
    from PIL import Image,ImageDraw
    if not lines:
        return Image.new("RGB",(360,80),"white")
    original=Image.open(io.BytesIO(image)).convert("RGB")
    mask=Image.new("L",original.size,0)
    draw=ImageDraw.Draw(mask)
    for row in lines:
        for poly,_ in row:draw.polygon(poly,fill=255)
    box=mask.getbbox()
    area=Image.composite(original,Image.new("RGB",original.size,"white"),mask).crop(box)
    # The white margin is outside the original source. No new data is typeset.
    bordered=Image.new("RGB",(area.width+20,area.height+20),"white")
    bordered.paste(area,(10,10))
    return bordered
def prepare(archive,write):
    import duckdb
    assert digest(archive.read_bytes())==ARCHIVE
    table=duckdb.connect().execute("select image.bytes, ground_truth from read_parquet(?)",[str(archive)])
    records={}
    while True:
        result=table.fetchone()
        if result is None:break
        original,gt_raw=result
        gt=json.loads(gt_raw)
        idx=gt["meta"]["image_id"]
        key=f"receipt{idx:03d}"
        lines=selected(gt)
        png=io.BytesIO()
        crop(original,lines).save(png,format="PNG")
        image=png.getvalue()
        file=STUDY/"crops"/(key+".png")
        if write:
            file.parent.mkdir(exist_ok=True)
            file.write_bytes(image)
        else:
            assert file.read_bytes()==image,(key,"crop changed")
        expected={}
        annotations={}
        for tag,field in FIELDS.items():
            t=gt["gt_parse"].get("total",{}).get(tag.split(".")[1])
            amounts=[] if t is None else t if isinstance(t,list) else [t]
            expected[field]=[amount(x) for x in amounts]
            annotated=[" ".join(w["text"] for w in part["words"] if not w["is_key"]) for part in gt["valid_line"] if part["category"]==tag]
            annotations[field]=[amount(x) for x in annotated]
        records[key]=dict(image_id=idx,path="crops/"+file.name,sha256=digest(image),
                          full_image_sha256=digest(original),annotation_sha256=digest(gt_raw.encode()),
                          text=[" ".join(w for _,w in line) for line in lines],expected=expected,word_level=annotations)
    assert sorted(r["image_id"] for r in records.values())==list(range(100))
    path=STUDY/"source-records.json"
    records=dict(sorted(records.items()))
    if write:save(path,records)
    else:assert read(path)==records
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("--write",action="store_true")
    a=ap.parse_args()
    prepare(a.archive,a.write)
