"""Compare signed final operator sheets by field, independent of CSV row order."""
import argparse
from collections import Counter,defaultdict
import csv
import hashlib
import io
import json
import re
from handover import PLAN,STUDY,read,save
from ledger import states

# These equivalent spellings retain the registered strict checks in parallel.
ALIASES={"paper":{"미색지":"미색","미색용지":"미색"},"cover":{"청록색":"청록"},
         "binding":{"중철제본":"중철"},"body":{"흑백인쇄":"흑백","흑백본문":"흑백"},
         "method":{"방문수령":"방문","직접방문수령":"방문","직접수령":"방문"},
         "folder":{"회색폴더":"회색"}}
def canonical(field,text):
    compact=re.sub(r"\s+","",text.strip()).casefold()
    return ALIASES.get(field,{}).get(compact,compact)
def run(write):
    reference=states()
    results={}
    for case,steps in reference.items():
        fields=dict(PLAN["cases"][case]["expected"][1:])
        for arm in PLAN["arms"]:
            key=case+"-"+arm
            d=STUDY/"runs/pilot"/key
            record=read(d/"result.json")
            final=record["turns"]["final"]
            if final["status"]!="completed":
                results[key]={"status":final["status"]}
                continue
            raw=(d/"final.txt").read_bytes()
            assert hashlib.sha256(raw).hexdigest()==final["response_sha256"]
            try:rows=list(csv.reader(io.StringIO(raw.decode().strip()),strict=True))
            except csv.Error:rows=[]
            header=rows[:1]==[["field","value"]]
            offered=defaultdict(list)
            invalid=[]
            for row in rows[1:] if header else rows:
                if len(row)==2:offered[row[0]].append(row[1])
                else:invalid.append(row)
            scored={}
            for name,expected in fields.items():
                current=offered.pop(name,[])
                exact=current==[expected]
                semantic=len(current)==1 and canonical(name,current[0])==canonical(name,expected)
                changes=[i+1 for i,x in enumerate(steps) if i==0 or steps[i-1][name]!=x[name]]
                scored[name]=dict(expected=expected,delivered=current,exact=exact,equivalent=semantic,last_value_change=changes[-1])
            results[key]=dict(status="completed",header=header,fields=scored,unrequested=dict(offered),malformed=invalid,
                              notes_over_100=[s for s,t in record["turns"].items() if t.get("words",0)>100])
    dest=STUDY/"operator-results.json"
    if write:save(dest,results)
    else:assert read(dest)==results
    for k,v in results.items():
        if v["status"]=="completed":print(k,len(v["fields"]),sum(s["exact"] for s in v["fields"].values()),sum(s["equivalent"] for s in v["fields"].values()))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    run(ap.parse_args().write)
