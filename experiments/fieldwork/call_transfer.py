"""Preserve independent new conversations and compare uncertain closure readings with their source."""
import argparse
from relay import HERE,read,write
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"desk-delivery"}
def save(p,s):
    if p.exists():assert read(p)==s
    else:write(p,s)
ap=argparse.ArgumentParser();ap.add_argument("action",choices=["reserve","compare"]);a=ap.parse_args()
for folder in sorted(HERE.parent.glob("113[4-7]-*")):
    if a.action=="reserve":
        p=read(folder/"reserved.json");keys=p["sequence"][:4]
        save(folder/"new-calls.json",{**p,"sequence":keys,"cases":{k:p["cases"][k] for k in keys}})
        continue
    p=read(folder/"pilot.json");reader=read(folder/"reader-pilot.json");same={};direct={}
    for f in sorted((folder/"runs/reader-pilot").glob("*/result.json")):
        r=read(f);k=r["case"]
        if not all(r["checks"].values()):
            for i in (1,2,3):same[k+"-r"+str(i)]=reader["cases"][k]
            for key in [k,k.rsplit("-",1)[0]+("-pending" if k.endswith("confirmed") else "-confirmed")]:
                c=p["cases"][key];dialog=c["input"].split("\n\nPlease leave")[0]
                direct[key]={"input":dialog+"\n\nAt the cutoff, does the service report the order or reservation as having gone through? Enter CONFIRMED, PENDING or UNKNOWN.",
                    "expected":{"format":"value","value":c["state"]}}
    for label,items in (("repeat-reader",same),("direct-status",direct)):
        if items:save(folder/(label+".json"),{**BASE,"instruction":reader["instruction"],"sequence":list(items),"cases":items})
