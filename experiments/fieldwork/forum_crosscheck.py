"""Recalculate disputed source rows independently of Excel and of the published answers."""
import argparse
import calendar
import datetime as dt
import re
from collections import Counter
from relay import HERE,read,write

def records(folder):
    return {**read(folder/"pilot.json")["cases"],**read(folder/"held-out.json")["cases"]}

def intervals(c):
    s=next(iter(c["inputs"].values()));out={}
    epoch=dt.date(1899,12,30)
    for cell in c["cells"]:
        col=cell[0];r=int(cell[1:]);m=re.search(r"([A-Za-z]+) (\d{4})",s[col+"1"])
        start=dt.datetime.strptime(m[0],"%b %Y").date();end=dt.date(start.year,start.month,calendar.monthrange(start.year,start.month)[1])
        a=(start-epoch).days;b=(end-epoch).days;team=s["G"+str(r)]
        any_open=[];at_end=[]
        for i in range(2,13):
            h=str(i);created=s.get("C"+h);closed=s.get("D"+h)
            if s.get("B"+h)!=team or not isinstance(created,(int,float)) or created>b:continue
            if closed is None or closed>=a:any_open.append(s["A"+h])
            if closed is None or closed>b:at_end.append(s["A"+h])
        out[cell]={"open_during_month":any_open,"open_at_month_end":at_end}
    return out

def adjacent(c):
    s=next(iter(c["inputs"].values()));out={}
    for cell in c["cells"]:
        col=cell[0];bits=[s.get(col+str(i)) for i in range(3,15)]
        groups=[];run=[]
        for i,b in enumerate(bits+[None],3):
            if b==1:run.append(i)
            elif run:groups.append(run);run=[]
        out[cell]={"eligible_groups":[g for g in groups if len(g)>=2],"all_ones":sum(len(g) for g in groups),
                   "count":sum(len(g) for g in groups if len(g)>=2)}
    return out

def trucks(c):
    data=c["inputs"]["Data"];report=c["inputs"]["Report"];out={}
    for cell in c["cells"]:
        i=cell[1:];tokens={t.strip() for t in str(report.get("C"+i,"")).split(",")}
        matched=[]
        for h in range(3,32):
            j=str(h)
            if data.get("A"+j)==report.get("A"+i) and data.get("B"+j)==report.get("B"+i) and str(data.get("C"+j)) in tokens:
                matched.append([h,data.get("C"+j),data.get("D"+j)])
        out[cell]={"matching_source_rows":matched,"sum":round(sum(float(t[2]) for t in matched if isinstance(t[2],(float,int))),8)}
    return out

def markers(c):
    s=next(iter(c["inputs"].values()));out={};prev=None
    for i in range(1,67):
        h=str(i);here=s.get("B"+h)
        if here!=1:continue
        if prev is not None and "C"+h in c["cells"]:
            middle=[j for j in range(prev+1,i) if isinstance(s.get("A"+str(j)),(int,float)) and s["A"+str(j)]>0]
            out["C"+h]={"strictly_between":middle,"previous_boundary":s.get("A"+str(prev)),"current_boundary":s.get("A"+h)}
        prev=i
    return out

def first_product_ids(c):
    s=next(iter(c["inputs"].values()));seen={};out={}
    for i in range(2,44):
        key=s.get(f"A{i}")
        if key and key not in seen:seen[key]=len(seen)+1
        out[f"B{i}"]={"product":key,"assigned":seen.get(key)}
    return out

def last_date(c):
    s=next(iter(c["inputs"].values()));origin=dt.date(1899,12,30)
    days=[(i,origin+dt.timedelta(days=s["A"+str(i)])) for i in range(1,12) if "A"+str(i) in s]
    return {"last_row":days[-1][0],"date_in_last_row":days[-1][1].isoformat(),
            "greatest_date":max(d for i,d in days).isoformat(),"reference":c["cells"]["B1"]}

def colours(c):
    s=next(iter(c["inputs"].values()));row=next(str(i) for i in (2,3) if s.get("A"+str(i))==s["B6"])
    return {"matches_in_header_order":[s[col+"1"] for col in "BCDEFG" if s.get(col+row,0)>0],
            "available_destination_cells":list(c["cells"])}

def period(c):
    s=next(iter(c["inputs"].values()));date=s["B2"]
    active=[r for r in range(4,15) if s["C"+str(r)]<date<s["D"+str(r)]]
    return {"matching_period_rows":active,"requested_rows_above_including_match":
            ["E"+str(r) for r in range(4,(max(active)+1) if active else 4)]}

CHECKS={1094:markers,1102:adjacent,1105:trucks,1106:intervals,1115:first_product_ids,1117:colours,1121:last_date,1130:period}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");a=ap.parse_args()
    for n,check in CHECKS.items():
        folder=next(HERE.parent.glob(f"{n}-*"));out={k:check(case["expected"]) for k,case in records(folder).items()}
        p=folder/"source-crosscheck.json"
        if a.write:write(p,out)
        else:assert read(p)==out
