"""Generate original, legible event-desk forms and matched typed inventories."""
import hashlib
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
NAMES=["Alex Rowan","Ari Lane","Avery Hill","Bea Vale","Casey Moss","Dana Reed","Eli West","Emery Park","Finley Bell","Fran Cole","Iris Dale","Jamie Hart","Jules Sage","Kai Woods","Lee Snow","Mica Shaw","Morgan Ray","Noel King","Quinn Rose","Remy Hale","Riley Kim","Robin Lake","Sam Chen","Toni Green"]
COLUMNS=["Standard","Vegetarian","Collected"]
INSTRUCTION=(
    "At the event lunch desk, I need the names of people who ordered a vegetarian lunch "
    "and have not collected it yet. Use the attached or typed desk sheet. Return CSV with header name, "
    "one person per row. If nobody qualifies, return just the header. No tools."
)


def inventory(seed):
    rng=random.Random(6400+seed)
    result=[]
    for name in rng.sample(NAMES,18):
        veg=rng.choice([True,False])
        collected=rng.choice([True,True,False])
        result.append({"name":name,"Standard":not veg,"Vegetarian":veg,"Collected":collected})
    if seed==0:
        for row in result:
            if row["Vegetarian"]:
                row["Collected"]=True
    if seed==1:
        for row in result:
            if row["Vegetarian"]:
                row["Collected"]=True
        result[-1].update(Standard=False,Vegetarian=True,Collected=False)
    return result


def image(sheet,columns,filename):
    img=Image.new("RGB",(930,976),"white")
    d=ImageDraw.Draw(img)
    title=ImageFont.load_default(size=28)
    text=ImageFont.load_default(size=22)
    d.text((38,24),"Volunteer lunch collection",fill="black",font=title)
    d.text((38,71),"Name",fill="black",font=text)
    xs=[418,615,813]
    for x,key in zip(xs,columns):
        d.text((x,84),key,font=text,fill="black",anchor="mm")
    for i,row in enumerate(sheet):
        y=110+i*46
        d.line((30,y,900,y),fill="#a0a5a9",width=1)
        d.text((38,y+23),row["name"],fill="black",font=text,anchor="lm")
        for x,key in zip(xs,columns):
            d.rectangle((x-11,y+12,x+11,y+34),outline="#333333",width=2)
            if row[key]:
                d.line([(x-8,y+23),(x-2,y+29),(x+10,y+14)],fill="black",width=4)
    d.line((30,110+46*len(sheet),900,110+46*len(sheet)),fill="#a0a5a9")
    img.save(filename)


def main():
    folder=ROOT/"forms"
    folder.mkdir(exist_ok=True)
    cases={}
    inventories={}
    for i in range(8):
        sheet=inventory(i)
        name=f"desk{i+1:02}"
        inventories[name]=sheet
        expected=[["name"]]+[[r["name"]] for r in sheet if r["Vegetarian"] and not r["Collected"]]
        for order,columns in [("meal-first",COLUMNS),("pickup-first",["Collected","Standard","Vegetarian"])]:
            pic=folder/(name+"-"+order+".png")
            image(sheet,columns,pic)
            typed="Name | "+" | ".join(columns)+"\n"+"\n".join(r["name"]+" | "+" | ".join("checked" if r[c] else "empty" for c in columns) for r in sheet)
            for mode in ("scan","typed"):
                case={"input":"Use this completed lunch collection form." if mode=="scan" else typed,"expected":expected}
                if mode=="scan":
                    case["images"]={"forms/"+pic.name:hashlib.sha256(pic.read_bytes()).hexdigest()}
                cases[f"{name}-{order}-{mode}"]=case
    seq=list(cases)
    random.Random(64).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":seq,
          "design":"Eight independent fictional 18-name desk lists. Two controlled cases have zero and one uncollected vegetarian meal; the other six are seeded. Within a desk, cross column order and image/typed input, keeping all marks fixed. Score the selected set and missing/extra people separately from wrappers. Verify rendered marks at the actual image coordinates and compare with typed inputs. Repeat the first two distinct desks with a wrong selected set under all four conditions four times each. No photographs of people or actual orders are used."}
    for fn,data in [("pilot.json",plan),("inventory.json",inventories)]:
        (ROOT/fn).write_bytes((json.dumps(data,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

