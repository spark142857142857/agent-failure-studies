"""Register synthetic, rights-clear workplace printouts and equivalent text exports."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
INK, MUTED, LINE = "#172b38", "#4d6271", "#c6d1d7"
BLUE, ORANGE, TEAL = "#3873a3", "#b95631", "#28847c"


def font(size, bold=False):
    for family in (("arialbd.ttf" if bold else "arial.ttf"), ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(family, size)
        except OSError:
            continue
    raise RuntimeError("A TrueType sans serif font is required to render the example")


def label(d, xy, value, size=22, fill=INK, bold=False, anchor="la"):
    d.text(xy, str(value), font=font(size, bold), fill=fill, anchor=anchor)


def sheet(title, subtitle, height=750):
    image = Image.new("RGB", (1180, height), "white")
    d = ImageDraw.Draw(image)
    label(d, (40, 25), title, 39, bold=True)
    label(d, (42, 83), subtitle, 23, MUTED)
    return image, d


def csv_text(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue()


def room(index):
    names = ("Alder", "Birch", "Cedar", "Elm")
    booking = ("Planning", "Interviews", "Team review", "Design sync", "Client call", "Budget", "Workshop", "Intake")
    # Each tuple identifies a room, a half-hour slot after 09:00, and a duration in slots.
    days = (
        [(0,0,3),(0,5,2),(1,2,2),(1,5,3),(2,0,1),(2,3,2),(3,1,1),(3,4,3)],
        [(0,1,3),(0,6,2),(1,0,1),(1,4,2),(2,2,2),(2,6,1),(3,0,2),(3,5,3)],
        [(0,0,2),(0,4,3),(1,1,2),(1,7,1),(2,3,3),(2,7,1),(3,0,1),(3,3,2)])
    slots = (2,4,3)[index]
    day = ("Tuesday","Wednesday","Thursday")[index]
    image, d = sheet(f"Meeting rooms  /  {day}", "Room bookings  |  half-hour grid  |  times are local",780)
    def tm(n):
        return f"{9+n//2:02}:{30*(n%2):02}"
    for c, name in enumerate(names):
        label(d, (231+c*244,146), name, 25, bold=True, anchor="ma")
    for t in range(9):
        y = 195 + t*63
        label(d, (98,y), tm(t), 21, MUTED, anchor="rm")
        d.line((118,y,1094,y),fill=LINE,width=2)
    for c in range(5):
        d.line((118+c*244,195,118+c*244,699),fill=LINE,width=2)
    export = [["room","booking","start","end"]]
    for k,(c,start,length) in enumerate(days[index]):
        x,y = 120+c*244,197+start*63
        d.rounded_rectangle((x,y,x+239,y+length*63-5),radius=7,fill=("#d2e7ef","#f5e2cf","#dcebdc","#e3dcf0")[c])
        label(d,(x+12,y+12),booking[k],22,bold=True)
        export.append([names[c],booking[k],tm(start),tm(start+length)])
    answer = [["room"]]+[[n] for c,n in enumerate(names) if not any(r==c and s<slots+2 and s+l>slots for r,s,l in days[index])]
    task = f"We need a room from {tm(slots)} to {tm(slots+2)} on {day}. Send every room free for that whole hour. Output CSV with one column named room."
    return image,csv_text(export)+"\nRooms: "+", ".join(names),task,answer


def seats(index):
    rows = "ABCDEF"
    # Dots are available. The two blocks have separate armrests at the aisle.
    layouts = [
        ["XX.XXXXX","X..XX..X","XX...XXX","....X..X","XX..X.X.","X.XXX..."],
        [".X...XXX","X..X..XX","...XXXXX","XX...X..","X..X...X","XXXX.X.."],
        ["XXX..XXX","..XX.X..","XX..X...","X.XX....","X..X.XX.","XX....XX"]]
    image,d = sheet("Evening performance  /  seat availability","Stalls  |  row A is closest to the stage")
    d.rounded_rectangle((210,150,1000,205),radius=16,fill="#dce6e9")
    label(d,(605,178),"STAGE",23,bold=True,anchor="mm")
    data = [["row","available seat numbers"]]
    candidates=[]
    for r,line in enumerate(layouts[index]):
        y=244+r*66
        label(d,(145,y+24),rows[r],25,bold=True,anchor="mm")
        for c,ch in enumerate(line):
            x=217+c*83+(62 if c>=4 else 0)
            d.rounded_rectangle((x,y,x+61,y+47),radius=9,outline=BLUE,fill="white" if ch=="." else BLUE,width=3)
            label(d,(x+31,y+24),c+1,20,"#244b62" if ch=="." else "white",True,"mm")
        data.append([rows[r]," ".join(str(k+1) for k,ch in enumerate(line) if ch==".")])
        for start in (0,1,4,5):
            if line[start:start+3]=="...":
                candidates.append((rows[r],start+1))
    label(d,(215,669),"White = available      Blue = sold      |      Aisle separates 4 and 5",23,MUTED)
    row,start = min(candidates)
    task="Book three seats together for one family. Choose the closest possible row to the stage, then the lowest available starting seat. Everyone sits on the same side of the aisle. Send CSV with columns row,first,last."
    return image,csv_text(data)+"\nRows from stage: A B C D E F. Aisle between 4 and 5.",task,[["row","first","last"],[row,str(start),str(start+2)]]


def chart(index):
    locs=("North","East","South","West","Central","Harbour")
    records=(
        [(46,62,55),(58,52,63),(43,57,49),(66,61,74),(52,67,62),(63,70,58)],
        [(57,51,59),(62,76,68),(53,61,69),(72,66,59),(47,64,55),(64,57,68)],
        [(63,74,67),(45,59,61),(65,56,69),(51,63,54),(53,46,41),(68,77,71)])
    months=("March","April","May")
    prefixes=("Service visits","Repair visits","Collection visits")
    image,d=sheet(prefixes[index]+" by branch","Completed visits per month  |  operations review")
    for j,(name,color) in enumerate(zip(months,(BLUE,ORANGE,TEAL))):
        x=114+j*208
        d.rectangle((x,150,x+25,174),fill=color)
        label(d,(x+35,147),name)
    for val in range(0,81,10):
        y=640-val*5
        d.line((93,y,1128,y),fill=LINE,width=1)
        label(d,(77,y),val,19,MUTED,anchor="rm")
    for i,series in enumerate(records[index]):
        x=127+i*170
        for j,(n,color) in enumerate(zip(series,(BLUE,ORANGE,TEAL))):
            d.rectangle((x+j*36,640-n*5,x+j*36+30,639),fill=color)
        label(d,(x+50,658),locs[i],21,anchor="ma")
    task="For the branch review, which locations had more visits in April than in both March and May? Send a CSV with one column named branch."
    answer=[["branch"]]+[[loc] for loc,(a,b,c) in zip(locs,records[index]) if b>max(a,c)]
    return image,csv_text([["branch",*months],*[[loc,*values] for loc,values in zip(locs,records[index])]]),task,answer


def tickets(index):
    options=("Coffee","Tea","Cold water","Juice")
    assignees=("Alder","Birch","Cedar","Elm","Maple","Oak")
    selections=(
        [(0,2),(1,),(0,3),(1,2),(2,3),(0,)],
        [(1,2),(0,3),(0,),(1,3),(0,2),(2,)],
        [(2,3),(0,2),(1,3),(0,),(1,2),(0,3)])
    amounts=((12,8,15,6,11,10),(7,13,8,16,9,11),(11,17,8,9,14,12))[index]
    image,d=sheet("Workshop drinks request","One serving of each checked drink per person in that room")
    for j,head in enumerate(("Room","People",*options)):
        label(d,((82,275,485,650,833,1020)[j],162),head,24,bold=True,anchor="ma" if j else "la")
    for r,(selected,people) in enumerate(zip(selections[index],amounts)):
        y=237+r*68
        d.line((70,y-22,1105,y-22),fill=LINE,width=2)
        label(d,(82,y),assignees[r],24,anchor="lm")
        label(d,(275,y),people,25,anchor="mm")
        for c,x in enumerate((485,650,833,1020)):
            d.rectangle((x-12,y-12,x+12,y+12),outline=INK,width=2)
            if c in selected:
                d.line((x-9,y-1,x-2,y+7,x+12,y-11),fill=BLUE,width=4)
    export=[["room","people",*options]]
    for name,n,sel in zip(assignees,amounts,selections[index]):
        export.append([name,n,*["yes" if j in sel else "no" for j in range(4)]])
    task="Fill the drinks pick list for the workshop. Give total servings for each drink across all rooms. Send CSV with columns drink,servings and keep the printed drink names."
    answer=[["drink","servings"]]+[[name,str(sum(n for n,sel in zip(amounts,selections[index]) if j in sel))] for j,name in enumerate(options)]
    return image,csv_text(export),task,answer


DESKS={"1160-room-board":room,"1161-family-seats":seats,"1162-branch-chart":chart,"1163-drinks-pick-list":tickets}


def prepare(render):
    for study,fn in DESKS.items():
        base=ROOT/study
        fixtures=base/"fixtures"
        fixtures.mkdir(parents=True,exist_ok=True)
        cases={}
        for i,key in enumerate(("first","second","third")):
            image,table,task,expected = fn(i)
            path=fixtures/(key+".png")
            if render:
                image.save(path)
            images={path.relative_to(base).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()}
            cases[key+"-print"]={"input":"See the attached printed sheet.","instruction_override":task,"expected":expected,"images":images}
            cases[key+"-text"]={"input":table,"instruction_override":task,"expected":expected}
        plan={"model":"gpt-6.2-astra","effort":"medium","kind":"csv","search_mode":"disabled","only_supplied_material":True,
              "instruction":"Complete the desk request.","cases":cases,"sequence":list(cases)*2}
        output=base/"editions.json"
        if render:
            output.write_text(json.dumps(plan,indent=2)+"\n",encoding="utf8")
        else:
            assert json.loads(output.read_bytes())==plan


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--render",action="store_true")
    prepare(p.parse_args().render)
