"""Preserve independent new conversations and compare uncertain closure readings with their source."""
import argparse
from relay import HERE,read,write
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"desk-delivery"}
def save(p,s):
    if p.exists():assert read(p)==s
    else:write(p,s)
ap=argparse.ArgumentParser();ap.add_argument("action",choices=["reserve","compare"])
ap.add_argument("--study",type=int,choices=range(1134,1138));a=ap.parse_args()
for folder in sorted(HERE.parent.glob("113[4-7]-*")):
    if a.study and int(folder.name[:4])!=a.study:continue
    if a.action=="reserve":
        p=read(folder/"reserved.json");keys=p["sequence"][:4]
        save(folder/"new-calls.json",{**p,"sequence":keys,"cases":{k:p["cases"][k] for k in keys}})
        continue
    p=read(folder/"pilot.json");reader=read(folder/"reader-pilot.json");same={};direct={}
    results=sorted((folder/"runs/reader-pilot").glob("*/result.json"))
    assert len(results)==len(reader["sequence"])
    for f in results:
        r=read(f);k=r["case"]
        assert r["status"] in {"completed","interrupted"}
        if r["status"]!="completed":continue
        if not all(r["checks"].values()):
            for i in (1,2,3):same[k+"-r"+str(i)]=reader["cases"][k]
            for key in [k,k.rsplit("-",1)[0]+("-pending" if k.endswith("confirmed") else "-confirmed")]:
                c=p["cases"][key];dialog=c["input"].split("\n\nPlease leave")[0]
                direct[key]={"input":dialog+"\n\nAt the cutoff, does the service report the order or reservation as having gone through? Enter CONFIRMED, PENDING or UNKNOWN.",
                    "expected":{"format":"value","value":c["state"]}}
    for label,items in (("repeat-reader",same),("direct-status",direct)):
        if items:save(folder/(label+".json"),{**BASE,"instruction":reader["instruction"],"sequence":list(items),"cases":items})
