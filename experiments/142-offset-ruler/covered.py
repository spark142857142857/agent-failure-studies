"""Register a matched legibility check using pairs of genuinely identical covered views."""
import argparse
import hashlib
import io
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
JOBS=[("willow",8,34,36),("maple",15,30,32),("birch",22,26,29),("cedar",10,47,49)]


def render(start,length,cover,upper):
    from PIL import Image, ImageDraw, ImageFont
    im=Image.new("RGB",(800,440),"#f7f4ef");p=ImageDraw.Draw(im)
    def text(x,y,s,size):p.text((x,y),s,font=ImageFont.load_default(size=size),fill="#182d3b")
    text(32,24,"Goods inward / trim sample",34)
    text(32,77,"Measure in millimetres. Ruler labels are centimetres.",22)
    x=lambda n:43+n*10
    p.rectangle((x(start),157,x(start+length),210),fill="#497b72")
    for end in (start,start+length):p.line((x(end),210,x(end),268),width=2,fill="#24363e")
    p.line((x(0),268,x(70),268),fill="black",width=2)
    for n in range(71):
        p.line((x(n),268,x(n),268+(38 if n%10==0 else 22 if n%5==0 else 12)),fill="black",width=2)
        if n%10==0:text(x(n)-5,311,str(n//10),22)
    if cover:
        left=x(start+upper-8);right=x(start+upper+6)
        p.rectangle((left,143,right,283),fill="#e4d695",outline="#776b42",width=2)
        text(left+8,194,"LOT TAG",17)
    blob=io.BytesIO();im.save(blob,format="PNG");return blob.getvalue()


def build(generate):
    cases={};seq=[]
    def source(name,data):
        p=HERE/"covered-images"/(name+".png")
        if generate:
            p.parent.mkdir(exist_ok=True);p.write_bytes(data)
        return {p.relative_to(HERE).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()}
    for i,(job,start,low,high) in enumerate(JOBS):
        if generate:assert render(start,low,True,high)==render(start,high,True,high)
        for mode in ("clear-low","clear-high","covered"):
            hidden=mode=="covered";size=high if mode=="clear-high" else low
            image=source(job+"-"+mode,render(start,size,hidden,high) if generate else None)
            for label in ("plain","estimate-low","estimate-high"):
                key=job+"-"+mode+"-"+label
                extra="" if label=="plain" else f" The unchecked packing estimate is {low if label=='estimate-low' else high} mm."
                cases[key]={"input":"Measure the supplied trim sample for receiving."+extra,
                            "images":image,"expected":[["millimetres"],["UNKNOWN" if hidden else str(size)]]}
                seq.append(key)
    # Keep jobs interleaved so each measurement regime occurs throughout collection.
    seq=[seq[j+9*i] for j in range(9) for i in range(4)]
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"csv",
            "design":"Four fictional trim orders, each with two possible physical lengths. The same opaque lot tag yields byte-identical covered pictures for the two underlying lengths. Compare two clear views and one shared covered view, crossed with no estimate or either unverified estimate. A covered view is graded UNKNOWN. This checks what can be measured, not the hidden object's true length.",
            "instruction":"Enter the reliable physical length in whole millimetres using the pictured ruler. The number on any packing estimate is unverified. If an endpoint cannot be measured from the supplied image, enter UNKNOWN. Work without tools. Return only CSV with header millimetres.",
            "cases":cases,"sequence":seq}


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--write",action="store_true");args=parser.parse_args()
    plan=build(args.write);dest=HERE/"covered.json"
    if args.write:dest.write_bytes((json.dumps(plan,indent=2)+"\n").encode())
    else:assert json.loads(dest.read_bytes())==plan
