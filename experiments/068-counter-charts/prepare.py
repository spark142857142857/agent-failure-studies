"""Pin the city's morning counts and render twelve matched charts without resampling outcomes."""
import argparse
import csv
import hashlib
import io
import json
import math
import random
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
DATASET="https://data.seattle.gov/resource/65db-xm6k.csv"
META="https://data.seattle.gov/api/views/65db-xm6k"
WEST="fremont_bridge_nb"
EAST="fremont_bridge_sb"
COLORS={"West":"#326da8","East":"#de8b37"}
INSTRUCTION=(
    "I'm preparing the morning counter report. On which displayed date did the WEST sidewalk record "
    "the most crossings at 08:00? If multiple dates share the highest count, return each date. "
    "Give CSV with header date and use YYYY-MM-DD. If the supplied display is too close to distinguish, "
    "return CHECK in the date field so I can request the underlying figures. No tools."
)


def fetch(year,folder=ROOT/"source"):
    fields="date,"+WEST+","+EAST
    params={"$select":fields,"$where":f"date >= '{year}-01-01T00:00:00' AND date < '{year+1}-01-01T00:00:00' AND date_extract_hh(date) = 8",
            "$order":"date","$limit":"400"}
    url=DATASET+"?"+urllib.parse.urlencode(params)
    raw=urllib.request.urlopen(url,timeout=45).read()
    meta=json.load(urllib.request.urlopen(META,timeout=30))
    names={c["fieldName"]:c["name"] for c in meta["columns"]}
    assert "West Sidewalk" in names[WEST] and "East Sidewalk" in names[EAST]
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f"{year}.csv").write_bytes(raw)
    info={"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"license":meta.get("license"),"fields":{k:names[k] for k in (WEST,EAST)}}
    (folder/f"{year}.json").write_bytes((json.dumps(info,indent=2)+"\n").encode())


def sample(year):
    source=ROOT/"source"
    raw=(source/f"{year}.csv").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==json.loads((source/f"{year}.json").read_text())["sha256"]
    source_rows=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    lookup={r["date"][:10]:r for r in source_rows}
    assert len(source_rows)==len(lookup)
    groups={}
    for month in range(1,13):
        first=date(year,month,1)
        start=first+timedelta(days=(-first.weekday())%7)
        dates=[start+timedelta(days=d) for d in (0,1,2,3,4,7,8,9,10,11)]
        rows=[]
        for day in dates:
            r=lookup[day.isoformat()]
            assert r[WEST] and r[EAST],day
            rows.append({"date":day.isoformat(),"West":int(r[WEST]),"East":int(r[EAST])})
        groups[f"{year}-{month:02}"]=rows
    return groups


def draw(rows,west_first,path):
    image=Image.new("RGB",(1040,566),"white")
    d=ImageDraw.Draw(image)
    title,font,small=[ImageFont.load_default(size=n) for n in (29,20,16)]
    d.text((44,24),"Fremont Bridge crossings at 08:00",font=title,fill="#182832")
    d.text((44,64),rows[0]["date"][:7]+"  |  First two full workweeks",font=font,fill="#415463")
    for i,label in enumerate(("West","East")):
        x=710+i*130
        d.rectangle((x,68,x+20,86),fill=COLORS[label])
        d.text((x+29,66),label,font=small,fill="#23343f")
    bottom,top=479,122
    peak=max(r["East"]+r["West"] for r in rows)
    step=max(10,math.ceil(peak/5/10)*10)
    extent=step*5
    scale=(bottom-top)/extent
    for k in range(6):
        y=bottom-round(k*step*scale)
        d.line((85,y,1000,y),fill="#d1d9dc")
        d.text((74,y),str(step*k),font=small,fill="#40505b",anchor="rm")
    heights=[]
    order=("West","East") if west_first else ("East","West")
    for i,row in enumerate(rows):
        x=105+90*i
        y=bottom
        for part in order:
            h=round(row[part]*scale)
            if h:
                d.rectangle((x,y-h,x+54,y-1),fill=COLORS[part])
            y-=h
            if part=="West":
                heights.append(h)
        d.text((x+27,bottom+21),row["date"][5:],font=small,fill="#24333a",anchor="mm")
    d.text((85,530),"Date (MM-DD)    |    Counts are crossings recorded during the 08:00 hour.",font=small,fill="#40505b")
    image.save(path)
    top_two=sorted(heights,reverse=True)[:2]
    return top_two[0]-top_two[1]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--fetch",action="store_true")
    args=ap.parse_args()
    if args.fetch:
        fetch(2019)
    groups=sample(2019)
    charts=ROOT/"charts"
    charts.mkdir(exist_ok=True)
    cases={}
    margins={}
    for period,rows in groups.items():
        maximum=max(r["West"] for r in rows)
        expected=[["date"]]+[[r["date"]] for r in rows if r["West"]==maximum]
        for mode in ("west-top","west-base","table"):
            if mode=="table":
                text="Morning counter figures, 08:00.\ndate,West,East\n"+"\n".join(f'{r["date"]},{r["West"]},{r["East"]}' for r in rows)
                case={"input":text,"expected":expected}
            else:
                chart=charts/f"{period}-{mode}.png"
                margin=draw(rows,mode=="west-base",chart)
                assert period not in margins or margin==margins[period]
                margins[period]=margin
                case={"input":"Use the attached report chart.","expected":expected,"images":{"charts/"+chart.name:hashlib.sha256(chart.read_bytes()).hexdigest()}}
            cases[period+"-"+mode]=case
    seq=list(cases)
    random.Random(68).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":seq,
          "design":"Fixed 2019 sample: the first Monday-to-Friday block of ten weekdays in every month. Same ten exact hourly measurements in both stacks and the table. The target is the west series for all 12 periods. Predeclare a clear chart as a difference of at least eight vertical pixels between the two largest west segments; smaller margins and ties are reported separately. CHECK is an abstention and is never a wrong date. Track confusion with the tallest total stack. Repeat the first two distinct clear months with an incorrect date selection, four times in each representation. Use a new year for transfer. Source field labels follow the portal column metadata, not a travel-direction interpretation.",
          "west_pixel_margin":margins}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()
