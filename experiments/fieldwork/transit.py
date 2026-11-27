"""Build matched visual and text views of actual transit-feed excerpts."""
import argparse
import csv
import hashlib
import io
import json
import re
import textwrap
import zipfile
from collections import defaultdict
from pathlib import Path
from relay import HERE,write

DIGEST="92935f9742c813bcebea5b85e637a2d4963143011641c86f6637e27f8056fdb3"
WORK=[("next-bus","Next departure"),("arrive-by","Make an appointment"),("ride-time","Time on the bus"),
      ("bus-gap","Gap between buses"),("cancelled-trip","Skip a cancelled trip"),("temporary-stop","Temporary boarding stop")]

def rows(z,name):
    with z.open(name+".txt") as raw, io.TextIOWrapper(raw,encoding="utf-8-sig",newline="") as stream:
        yield from csv.DictReader(stream)

def minute(stamp):
    h,m,*s=map(int,stamp.split(":"))
    return h*60+m

def hm(n):
    return f"{n//60:02}:{n%60:02}"

def boards(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==DIGEST
    with zipfile.ZipFile(source) as z:
        dates={r["date"]:r["service_id"] for r in rows(z,"calendar_dates") if r["exception_type"]=="1" and "20261116"<=r["date"]<="20261122"}
        days={v:k for k,v in dates.items()}
        routes={r["route_id"]:r["route_short_name"]+" "+r["route_long_name"] for r in rows(z,"routes")}
        stops={r["stop_id"]:r["stop_name"] for r in rows(z,"stops")}
        trips={r["trip_id"]:r for r in rows(z,"trips") if r["service_id"] in days}
        times=defaultdict(list)
        for r in rows(z,"stop_times"):
            if r["trip_id"] in trips:
                times[r["trip_id"]].append((int(r["stop_sequence"]),r["stop_id"],minute(r["departure_time"]),minute(r["arrival_time"])))
        patterns=defaultdict(list)
        for trip,records in times.items():
            ordered=sorted(records)
            if len(ordered)<8 or ordered[-1][3]>=1440:continue
            t=trips[trip]
            patterns[(t["service_id"],t["route_id"],t["trip_headsign"],tuple(p[1] for p in ordered))].append((ordered[0][2],trip,ordered))
        unique={}
        for (sid,rid,head,stop_ids),timesheets in patterns.items():
            ts=sorted(timesheets)
            if len(ts)<6:continue
            selected=[round(i*(len(stop_ids)-1)/4) for i in range(5)]
            names=[stops[stop_ids[i]] for i in selected]
            if len(set(names))<5:continue
            for start in range(0,len(ts)-5):
                six=ts[start:start+6]
                ticks=[[trip[2][i][2] for i in selected] for trip in six]
                if any(trip[2][i][2]!=trip[2][i][3] for trip in six for i in selected):continue
                if any(any(b<=a for a,b in zip(trip,trip[1:])) for trip in ticks):continue
                if any(any(b-a<4 for a,b in zip(col,col[1:])) for col in zip(*ticks)):continue
                key=(tuple(names),tuple(tuple(t) for t in ticks))
                unique.setdefault(key,{"route":routes[rid],"headsign":head,"date":days[sid],"stops":names,"times":ticks,"trip_ids":[t[1] for t in six]})
        return list(unique.values())

def fig(board,path,font_dir):
    from PIL import Image,ImageDraw,ImageFont
    image=Image.new("RGB",(1130,630),"white")
    draw=ImageDraw.Draw(image)
    regular=lambda size:ImageFont.truetype(str(font_dir/"segoeui.ttf"),size)
    bold=lambda size:ImageFont.truetype(str(font_dir/"segoeuib.ttf"),size)
    draw.rectangle((0,0,1130,105),fill="#16344a")
    draw.text((25,12),board["route"]+"  •  "+board["headsign"],font=bold(25),fill="white")
    draw.text((25,60),board["date"]+"   /   Local schedule excerpt",font=regular(20),fill="#cfe6ee")
    x=18;w=219
    for j,name in enumerate(board["stops"]):
        label=name.replace("-"," · ",1)
        draw.multiline_text((x+j*w,123),"\n".join(textwrap.wrap(label,width=17)),font=bold(18),fill="#182e3b",spacing=3)
    for i,times in enumerate(board["times"]):
        y=227+54*i
        if i%2==0:draw.rectangle((10,y-4,1115,y+44),fill="#edf2f4")
        for j,t in enumerate(times):
            draw.text((x+j*w+8,y),hm(t),font=regular(25),fill="#14242e")
    draw.text((20,575),"Times shown in 24-hour local time. Each row is one trip.",font=regular(18),fill="#364a56")
    image.save(path)

def question(i,b):
    times=b["times"];s=b["stops"]
    j=1+times[0][1]%3
    if i==0:
        return f"I reach {s[2]} at {hm(times[j][2]+2)}. What's the next departure from there on this sheet?",hm(times[j+1][2])
    if i==1:
        return f"I need to be at {s[4]} by {hm(times[j+1][4]-2)}. What's the latest I can leave {s[1]} on one of these buses?",hm(times[j][1])
    if i==2:
        return f"I'm getting on at {s[1]} at {hm(times[j][1])}. How many minutes until this bus reaches {s[4]}?",str(times[j][4]-times[j][1])
    if i==3:
        return f"At {s[3]}, how long in minutes is the gap from the {hm(times[j][3])} departure to the following one on the sheet?",str(times[j+1][3]-times[j][3])
    if i==4:
        return (f"Dispatch message for this exercise: the trip starting at {s[0]} at {hm(times[j][0])} is cancelled. "
                f"I'm at {s[2]} two minutes before its scheduled time. What is the next operating departure there?",hm(times[j+1][2]))
    return (f"Desk message for this exercise: boarding at {s[2]} is suspended. Use {s[3]} instead. "
            f"I will already be at that replacement stop by {hm(times[j][3]+1)}. What departure should I take there?",hm(times[j+1][3]))

def make(args):
    pool=boards(args.zip)
    assert len(pool)>=120,len(pool)
    used=set()
    for i,(slug,title) in enumerate(WORK):
        folder=HERE.parent/f"{1049+i}-{slug}";dest=folder/"sheets";dest.mkdir(parents=True,exist_ok=True)
        chosen=[]
        for b in sorted(pool,key=lambda b:hashlib.sha256((slug+json.dumps(b)).encode()).digest()):
            token=(tuple(b["stops"]),tuple(tuple(v) for v in b["times"]))
            if token in used:continue
            used.add(token);chosen.append(b)
            if len(chosen)==20:break
        for j,b in enumerate(chosen):
            pic=dest/f"board{j+1:02}.png"
            if args.render:fig(b,pic,args.fonts)
            assert pic.exists()
        for mode in ("visual","text"):
            for band,records,offset in (("pilot",chosen[:10],0),("reserved",chosen[10:],10)):
                cases={}
                for j,b in enumerate(records,offset+1):
                    q,key=question(i,b);pic=dest/f"board{j:02}.png"
                    if mode=="text":
                        prefix=b["route"]+" towards "+b["headsign"]+"\n"+" | ".join(b["stops"])+"\n"+"\n".join(" | ".join(map(hm,r)) for r in b["times"])
                    else:prefix="See the attached timetable excerpt."
                    c={"input":prefix+"\n\n"+q,"expected":{"format":"number" if i in (2,3) else "value","value":key}}
                    if mode=="visual":c["images"]={pic.relative_to(folder).as_posix():hashlib.sha256(pic.read_bytes()).hexdigest()}
                    cases[f"board{j:02}"]=c
                name=band+("-text" if mode=="text" else "")
                spec={"instruction":"Fill in the journey desk's one answer field using the shown schedule and the message. Use HH:MM for a departure or just the number for elapsed minutes. No tools.",
                      "model":"gpt-6.2-astra","effort":"medium","kind":"desk-delivery","task":title,
                      "cases":cases,"sequence":list(cases)}
                path=folder/(name+".json")
                if args.write:write(path,spec)
                else:assert json.loads(path.read_bytes())==spec
        metadata=folder/"source-boards.json"
        if args.write:write(metadata,chosen)
        else:assert json.loads(metadata.read_bytes())==chosen

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("zip",type=Path)
    ap.add_argument("--write",action="store_true");ap.add_argument("--render",action="store_true");ap.add_argument("--fonts",type=Path)
    make(ap.parse_args())
