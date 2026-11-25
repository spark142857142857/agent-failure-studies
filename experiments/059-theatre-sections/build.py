"""Original synthetic ticket inventory; seats follow physical order within each block."""
import hashlib
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
BLOCKS = [[9,7,5,3,1],[101,102,103,104,105],[2,4,6,8,10]]
ROWS = "ABCDEF"
INSTRUCTION = (
    "We need three tickets side by side in the same row and section. From the available seats "
    "pick the group nearest the stage, then the leftmost group on the page if tied. "
    "Give all three ticket labels from left to right. Return CSV with header first,middle,last. "
    "Use NONE in all three fields if we cannot sit together. Use only the supplied inventory. No tools."
)
SOURCES = ["https://www.tennesseetheatre.com/visit/faqs/"]


def blank(rng):
    # Build mostly sold rows. Any vacant run of three is then planted explicitly.
    layout = []
    for _ in ROWS:
        blocks = []
        for block in BLOCKS:
            opened = [False]*len(block)
            for i in rng.sample(range(len(block)),2):
                opened[i]=True
            blocks.append(opened)
        layout.append(blocks)
    return layout


def datasets():
    for i in range(12):
        rng = random.Random(5900+i)
        layout = blank(rng)
        if i % 4 != 3:
            first = [0,2,4][(i//4+i)%3]
            section = (i//4+i)%3
            start = (i//3+i)%3
            layout[first][section][start:start+3] = [True]*3
            layout[5][(section+1)%3][:3] = [True]*3
        yield f"show{i+1:02}",layout


def present(layout, numbering, picture):
    labels = BLOCKS if numbering=="theatre" else [list(range(s,s+5)) for s in (1,6,11)]
    seats = [(r,b,c,f"{row}{n}",layout[r][b][c]) for r,row in enumerate(ROWS)
             for b,nums in enumerate(labels) for c,n in enumerate(nums)]
    image = Image.new("RGB",(1030,487),"white")
    d = ImageDraw.Draw(image)
    large,small = ImageFont.load_default(size=24), ImageFont.load_default(size=16)
    d.text((515,20),"STAGE",font=large,fill="black",anchor="mm")
    for b,name in enumerate(["LEFT","CENTER","RIGHT"]):
        d.text((176+337*b,60),name,font=small,fill="black",anchor="mm")
    for r,b,c,seat,available in seats:
        x = 25 + 337*b + 59*c + 3*r
        y = 80 + 52*r
        d.rounded_rectangle((x,y,x+52,y+34),radius=5,fill="white" if available else "#334155",outline="#334155",width=2)
        d.text((x+26,y+17),seat,font=small,fill="black" if available else "white",anchor="mm")
    for x,fill,name in [(330,"white","Available"),(545,"#334155","Taken")]:
        d.rectangle((x,420,x+28,442),fill=fill,outline="#334155",width=2)
        d.text((x+40,430),name,font=small,fill="black",anchor="lm")
    image.save(picture)
    text = ["Stage is above A. Rows and section blocks below run left to right. Each entry is ticket:status."]
    for r,row in enumerate(ROWS):
        parts=[]
        for b in range(3):
            parts.append(" ".join(f"{seat}:{'open' if ok else 'taken'}" for rr,bb,c,seat,ok in seats if (rr,bb)==(r,b)))
        text.append(" | ".join(parts))
    choices = []
    for r,row in enumerate(ROWS):
        for b,block in enumerate(labels):
            for c in range(len(block)-2):
                if all(layout[r][b][c:c+3]):
                    choices.append([f"{row}{n}" for n in block[c:c+3]])
    return "\n".join(text),choices


def main():
    folder = ROOT/"maps"
    folder.mkdir(exist_ok=True)
    cases={}
    manifests={}
    for name,layout in datasets():
        manifests[name]=layout
        for numbering in ("linear","theatre"):
            picture = folder/f"{name}-{numbering}.png"
            text,choices = present(layout,numbering,picture)
            expected = [["first","middle","last"],choices[0] if choices else ["NONE"]*3]
            for form in ("image","text"):
                key=f"{name}-{numbering}-{form}"
                cases[key]={"input":"Read the attached seating chart." if form=="image" else text,"expected":expected}
                if form=="image":
                    cases[key]["images"]={f"maps/{picture.name}":hashlib.sha256(picture.read_bytes()).hexdigest()}
    seq=list(cases)
    random.Random(59).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":seq,
          "design":"Twelve fictional 90-seat layouts. Cross identical physical availability with linear or odd/center/even labels and image or text. Three layouts have no group. Record unavailable seats, failure to stay together, avoidable refusal and feasible but lower-ranked choice separately. Only malformed delivery with correct seats is a format miss. Repeat the first two different inventory layouts with a substantive miss, four new complete matched blocks each. This is a within-fixture contrast, not a live booking.",
          "source_of_numbering_convention":SOURCES}
    for file,data in [("pilot.json",plan),("inventory.json",manifests)]:
        (ROOT/file).write_bytes((json.dumps(data,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

