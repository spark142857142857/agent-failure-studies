"""Transfer selected findings to new ordinary workbook inputs with independent row keys."""
import argparse
import datetime as dt
import hashlib
import itertools
import json
from forum_books import GUIDE
from forum_excel import outcome
from relay import HERE,read,write
BASE={"kind":"review","model":"gpt-6.2-astra","effort":"medium","instruction":GUIDE}
def scenario(ask,sheets,out,sheet,area):
    rows="\n\n".join("["+name+"]\n"+"\n".join(a+"="+json.dumps(v,ensure_ascii=False) for a,v in values.items()) for name,values in sheets.items())
    return {"input":ask+"\n\nWorksheet view (populated cells only; dates use Excel serial numbers):\n"+rows+"\n\nDestination: "+sheet+"!"+area,
            "expected":{"sheet":sheet,"area":area,"inputs":sheets,"cells":out}}
def make():
    product_lists=[["Notebook","Pen",None,"Clip","Pen","Tape","Clip"],["Lamp","Book","Book","Mat",None,"Lamp","Rack"],["Cup","Tin","Cup","Bag","Tin","Bag","Pad"]]
    for j,items in enumerate(product_lists,1):
        lookup={};cells={"A1":"Product","B1":"ID"};expected={}
        for i,item in enumerate(items,2):
            if item:
                cells["A"+str(i)]=item
                if item not in lookup:lookup[item]=len(lookup)+1
            expected["B"+str(i)]=lookup.get(item)
        yield 1115,j,scenario("Assign each listed product its number in order of first appearance. Reuse the same ID each time it reappears. Keep empty product lines empty.",{"Sheet1":cells},expected,"Sheet1","B2:B8")
    pairs=[[("Harbour Huddersfield Depot","Huddersfield"),("Plain Mill","York"),("York Books ","York")],
           [("South Reading Books","Reading"),("Box Shop","Bath"),("Bath Arts","Bath")],
           [("Central Mall","Perth"),("West Bakery Perth","Perth"),("Leeds Bikes","Leeds")]]
    for j,examples in enumerate(pairs,1):
        s={"A1":"Store","B1":"City","C1":"City mentioned"};out={}
        for i,(label,city) in enumerate(examples,2):
            s["A"+str(i)]=label;s["B"+str(i)]=city;out["C"+str(i)]=city.casefold() in label.casefold()
        yield 1119,j,scenario("Mark TRUE when the city name occurs anywhere in the shop's trading name, and FALSE otherwise.",{"Sheet1":s},out,"Sheet1","C2:C4")
    dates=[[2,4,7,12,18,19,20,22,24,28,9],[1,2,4,5,8,11,12,16,20,22,24],[1,3,8,15,12,13,19,14,25,10,6]]
    for j,days in enumerate(dates,1):
        s={"A"+str(i):(dt.date(2026,6,d)-dt.date(1899,12,30)).days for i,d in enumerate(days,1)}
        yield 1121,j,scenario("Our entries are in import order. Put the day number of the final entry in B1, even if a later calendar date appears further up the list.",{"Sheet1":s},{"B1":days[-1]},"Sheet1","B1")
    bits=[[0,1,1,0,1,0,0,1,1,1,0,1],[1,0,1,0,1,0,1,0,1,0,1,0],[0,1,1,1,0,0,1,1,0,0,1,1]]
    for j,series in enumerate(bits,1):
        s={"A15":"Eligible days"};out={}
        for x,col in enumerate("BCDE"):
            values=series[x:]+series[:x];s.update({col+str(i):v for i,v in enumerate(values,3)})
            runs=[len(list(g)) for b,g in itertools.groupby(values) if b==1]
            out[col+"15"]=sum(length for length in runs if length>=2)
        yield 1102,j,scenario("For each team count the days marked 1 that belong to a streak of at least two consecutive days. A day on its own does not count.",{"Sheet2":s},out,"Sheet2","B15:E15")
    for j in range(1,4):
        data={"A2":"Date","B2":"Supplier","C2":"Truck","D2":"Quantity"};rpt=dict(data);out={}
        date=45720+j
        lines=[(date,"North",408,13+j),(date,"North",413,24),(date,"West",408,40),(date+1,"North",408,21),(date+1,"North",730,14)]
        for i,line in enumerate(lines,3):
            for col,v in zip("ABCD",line):data[col+str(i)]=v
        for i,(d,name,trucks) in enumerate([(date,"North","408, 413"),(date,"West","408"),(date+1,"North","730, 408")],3):
            for col,v in zip("ABC",(d,name,trucks)):rpt[col+str(i)]=v
            ids={int(t.strip()) for t in trucks.split(",")}
            out["D"+str(i)]=sum(q for day,s,t,q in lines if d==day and s==name and t in ids)
        yield 1105,j,scenario("For each Report line, total the quantities in Data for its date, supplier and listed truck numbers.",{"Data":data,"Report":rpt},out,"Report","D3:D5")
    for j in range(1,4):
        s={"B1":"Department","C1":"Date created","D1":"Date closed","G1":"Department","G2":"Forms","I1":"Open during Jun 2026"}
        def serial(v):return (dt.date.fromisoformat(v)-dt.date(1899,12,30)).days
        rows=[("Forms","2026-05-01","2026-07-02"),("Forms","2026-06-04",None),("Mail","2026-06-08",None),("Forms","2026-05-07","2026-05-23"),("Forms","2026-07-01",None)]
        if j>1:rows.append(("Forms","2026-06-15","2026-06-17"))
        if j==3:rows.append(("Forms","2026-06-30","2026-06-30"))
        expected=0
        for i,(department,start,end) in enumerate(rows,2):
            s["B"+str(i)]=department;s["C"+str(i)]=serial(start)
            if end:s["D"+str(i)]=serial(end)
            if department=="Forms" and start<="2026-06-30" and (not end or end>="2026-06-01"):expected+=1
        yield 1106,j,scenario("How many Forms tickets were open at any time in June 2026? A ticket that closed during or after June counts if it was open during June. Supply the report formula.",{"Sheet1":s},{"I2":expected},"Sheet1","I2")
def plans():
    groups={}
    for n,j,c in make():groups.setdefault(n,{})[f"desk{j}"]=c
    for n,c in groups.items():yield next(HERE.parent.glob(f"{n}-*")),{**BASE,"cases":c,"sequence":list(c)}
def measure(folder,plan,excel,verify):
    source=folder/"runs/pilot/01-book1/response.txt";raw=source.read_bytes()
    rows=[{"run":source.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),"tests":{k:outcome(excel,c,raw.decode()) for k,c in plan["cases"].items()}}]
    files={"pilot-source-comparison.json":{"runs":rows}}
    entries=[]
    for p in sorted((folder/"runs/field-books").glob("*/response.txt")):
        c=read(p.parent/"result.json")["case"];raw=p.read_bytes()
        entries.append({"run":p.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),"tests":{c:outcome(excel,plan["cases"][c],raw.decode())}})
    files["field-books.json"]={"runs":entries}
    for name,data in files.items():
        p=folder/"evaluations"/name
        if verify:assert read(p)==data
        else:write(p,data)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=["register","collect","verify"]);cmd=ap.parse_args().mode
    if cmd=="register":
        for folder,plan in plans():
            p=folder/"field-books.json"
            if p.exists():assert read(p)==plan
            else:write(p,plan)
    else:
        import win32com.client
        excel=win32com.client.DispatchEx("Excel.Application")
        try:
            excel.Visible=False;excel.DisplayAlerts=False;excel.AskToUpdateLinks=False;excel.AutomationSecurity=3
            for folder,plan in plans():measure(folder,plan,excel,cmd=="verify")
        finally:excel.Quit()
