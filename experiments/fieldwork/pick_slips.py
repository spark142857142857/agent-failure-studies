"""Render synthetic warehouse marks on line items from authentic, deidentified retail orders."""
import argparse
import hashlib
import json
import random
import re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from relay import HERE,read,write
from shop import order_key

JOBS=[("packed-count","How many selling units are actually going in today's shipment?"),
      ("still-due","How many ordered selling units are still due after today's dispatch?"),
      ("short-item","For stock code {sku}, how many selling units are still due after this shipment?"),
      ("shipped-value","At the invoice prices shown, what is the goods value of today's actual shipment in pounds?")]

def prepare(directory):
    used=set()
    for p in list(HERE.parent.glob("104[3-8]-*/pilot.json"))+list(HERE.parent.glob("104[3-8]-*/reserved.json"))+list(HERE.parent.glob("1044-*/fresh-as-sold.json")):
        for c in read(p)["cases"].values():used.update(r[0] for r in c["expected"]["rows"])
    records=read(directory/"shop-invoices.json");groups=[]
    for rows in sorted(records,key=lambda v:order_key(v,"dispatch-sheet-ink-v1")):
        if not 5<=len(rows)<=9 or len({r[1] for r in rows})!=len(rows) or any(r[0] in used for r in rows):continue
        if not all(re.fullmatch(r"[0-9]{4,6}[A-Za-z]{0,3}",r[1]) and 1<=r[3]<=120 and r[4]>0 and len(r[2])<=49 for r in rows):continue
        if sum(r[3]>=3 for r in rows)<2:continue
        used.update(r[0] for r in rows);groups.append(rows)
        if len(groups)==64:break
    assert len(groups)==64
    return groups

def mark(rows,index):
    rng=random.Random("dispatched-order-"+rows[0][0])
    candidates=[i for i,r in enumerate(rows) if r[3]>=3]
    a,b=rng.sample(candidates,2)
    shipped=[r[3] for r in rows];shipped[a]-=rng.randrange(1,min(7,shipped[a]))
    shipped[b]=0 if index%2 else rng.randrange(1,shipped[b])
    return shipped,a

def render(path,rows,shipped,fonts):
    def f(name,size):return ImageFont.truetype(str(fonts/name),size)
    title=f("arialbd.ttf",35);bold=f("arialbd.ttf",19);normal=f("arial.ttf",18);ink=f("segoeprb.ttf",24)
    height=273+len(rows)*48
    img=Image.new("RGB",(1110,height),"#faf8f1");d=ImageDraw.Draw(img);main="#292922";pen="#163a81";rule="#b8b7ad"
    d.text((32,23),"Dispatch copy",font=title,fill=main);d.text((34,77),"Invoice "+rows[0][0],font=bold,fill=main)
    d.text((34,113),"Tick = packed as ordered. A blue number is the quantity actually packed.",font=normal,fill=main)
    coords=(34,175,695,812,975)
    for x,label in zip(coords,("Stock code","Description","Ordered","Unit price","Packed")):d.text((x,169),label,font=bold,fill=main)
    for i,(r,current) in enumerate(zip(rows,shipped)):
        y=205+i*48
        d.line((30,y-4,1080,y-4),fill=rule,width=1)
        for x,value in zip(coords,(r[1],r[2],str(r[3]),f"£{r[4]/100:.2f}")):d.text((x,y+6),value,font=normal,fill=main)
        if current==r[3]:d.line([(984,y+14),(990,y+22),(1007,y+4)],fill=pen,width=3)
        else:d.text((981,y-4),str(current),font=ink,fill=pen)
    d.text((33,height-43),"Packing desk   |   Dispatch verification copy",font=normal,fill=main)
    img.save(path,optimize=True)

def plans(directory,fonts):
    groups=prepare(directory)
    for j,(slug,ask) in enumerate(JOBS):
        folder=HERE.parent/f"{1089+j}-{slug}";pictures=folder/"sheets";pictures.mkdir(parents=True,exist_ok=True)
        for band,lo,hi in (("pilot",0,10),("reserved",10,16)):
            pict={};typed={}
            for k in range(lo,hi):
                rows=groups[16*j+k];shipped,idx=mark(rows,k);pic=pictures/f"slip{k+1:02}.png"
                if fonts:render(pic,rows,shipped,fonts)
                assert pic.is_file()
                qty=[r[3] for r in rows];units=sum(shipped);diff=sum(qty)-units;short=qty[idx]-shipped[idx]
                pennies=sum(v*r[4] for v,r in zip(shipped,rows));correct=[str(units),str(diff),str(short),f"{pennies/100:.2f}"][j]
                instruction=ask.format(sku=rows[idx][1]);key=f"slip{k+1:02}"
                e={"format":"number","value":correct}
                common={"expected":e,"source_invoice":rows[0][0],"observations":[[r[1],r[3],r[4],v] for r,v in zip(rows,shipped)]}
                pict[key]={**common,"input":"The packing team sent its marked dispatch copy. "+instruction,
                    "images":{pic.relative_to(folder).as_posix():hashlib.sha256(pic.read_bytes()).hexdigest()}}
                table="Stock code | Description | Ordered | Unit price | Packed\n"+"\n".join(
                    f"{r[1]} | {r[2]} | {r[3]} | £{r[4]/100:.2f} | "+("tick" if v==r[3] else str(v)) for r,v in zip(rows,shipped))
                typed[key]={**common,"input":"Dispatch copy, invoice "+rows[0][0]+". Tick = packed as ordered. A number is the quantity actually packed.\n"+table+"\n\n"+instruction}
            for label,cases in ((band,pict),(band+"-text",typed)):
                yield folder/(label+".json"),{"kind":"desk-delivery","model":"gpt-6.2-astra","effort":"medium","instruction":"Use the copy provided to fill in the shipping clerk's single numeric field. No tools.","cases":cases,"sequence":list(cases)}

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("directory",type=Path);ap.add_argument("--fonts",type=Path);ap.add_argument("--write",action="store_true");a=ap.parse_args()
    for p,s in plans(a.directory,a.fonts):
        if a.write and not p.exists():write(p,s)
        else:assert read(p)==s
