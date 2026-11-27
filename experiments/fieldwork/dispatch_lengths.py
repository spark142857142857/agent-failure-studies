"""Compare ordinary order lengths with matched visual, text and line-by-line submissions."""
import argparse
import hashlib
import re
from pathlib import Path
from relay import HERE,read,write
from pick_slips import mark,render
from shop import order_key

def plans(src,fonts):
    folder=next(HERE.parent.glob("1089-*"));dest=folder/"follow-up-slips";dest.mkdir(exist_ok=True)
    records=read(src/"shop-invoices.json");seen=set()
    for p in list(HERE.parent.glob("10[89][0-9]-*/pilot.json"))+list(HERE.parent.glob("10[89][0-9]-*/reserved.json")):
        for c in read(p)["cases"].values():
            if "source_invoice" in c:seen.add(c["source_invoice"])
    for p in list(HERE.parent.glob("104[3-8]-*/pilot.json"))+list(HERE.parent.glob("104[3-8]-*/reserved.json"))+list(HERE.parent.glob("1044-*/fresh-as-sold.json")):
        for c in read(p)["cases"].values():seen.update(r[0] for r in c["expected"]["rows"])
    groups={}
    for lo,hi in ((6,9),(12,16),(20,25)):
        selected=[]
        for rows in sorted((v for v in records if lo<=len(v)<=hi),key=lambda r:order_key(r,"field-length-"+str(lo))):
            if rows[0][0] in seen or len(set(r[1] for r in rows))!=len(rows):continue
            if not all(re.fullmatch(r"[0-9]{4,6}[A-Za-z]{0,3}",r[1]) and 1<=r[3]<=120 and r[4]>0 and len(r[2])<=49 for r in rows):continue
            if sum(r[3]>=3 for r in rows)<2:continue
            seen.add(rows[0][0]);selected.append(rows)
            if len(selected)==24:break
        assert len(selected)==24
        groups[lo]=selected
    for part,start,end in (("field",0,16),("spare",16,24)):
        cases={label:{} for label in ("image","text","rows")}
        for lo,orders in groups.items():
            for i,rows in enumerate(orders[start:end],start):
                shipped,_=mark(rows,i);k=f"order{lo}-{i+1:02}";pic=dest/(k+".png")
                if fonts:render(pic,rows,shipped,fonts)
                digest=hashlib.sha256(pic.read_bytes()).hexdigest()
                obs=[[r[1],r[3],r[4],v] for r,v in zip(rows,shipped)]
                common={"source_invoice":rows[0][0],"observations":obs,"band_min":lo}
                ask="How many selling units actually went in this shipment?"
                expected={"format":"number","value":str(sum(shipped))}
                cases["image"][k]={**common,"input":"The warehouse sent its marked dispatch copy. "+ask,"images":{pic.relative_to(folder).as_posix():digest},"expected":expected}
                prefix="Dispatch copy, invoice "+rows[0][0]+". Tick = packed as ordered. A number is the quantity actually packed.\nStock code | Description | Ordered | Unit price | Packed\n"
                table="\n".join(f"{r[1]} | {r[2]} | {r[3]} | £{r[4]/100:.2f} | "+("tick" if v==r[3] else str(v)) for r,v in zip(rows,shipped))
                cases["text"][k]={**common,"input":prefix+table+"\n\n"+ask,"expected":expected}
                cases["rows"][k]={**common,"input":"Enter the packed quantity for every printed line, in order, as a JSON array of integers. Use zero for an item that did not ship.",
                    "images":{pic.relative_to(folder).as_posix():digest},"expected":{"format":"json","value":shipped}}
        for label,c in cases.items():
            yield folder/(part+"-"+label+".json"),{"model":"gpt-6.2-astra","effort":"medium","kind":"desk-delivery","instruction":"Complete the shipping clerk's requested field from the submitted copy. Enter just the requested value. No tools.","sequence":list(c),"cases":c}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("src",type=Path);ap.add_argument("--fonts",type=Path);ap.add_argument("--write",action="store_true");a=ap.parse_args()
    for p,s in plans(a.src,a.fonts):
        if a.write and not p.exists():write(p,s)
        else:assert read(p)==s
