"""Stress the schedule importer on release trees with gaps outside the active branch."""
import csv
import json
import tempfile
from pathlib import Path
from release_chain import HERE,HEADER,import_rows,same

STATES=("obsolete-gap","sibling","required-gap","independent-full","branch-full","linear")
EVENTS=(("Potters","Clay","Wheel"),("Stargazing","Orbit","Sky"),("Dance","Step","Turn"),("Drawing","Line","Ink"))


def inputs(i,state):
    _,a,b=EVENTS[i];h=i*10
    def put(k,n):return ["PUT",k,f"R{h+n}"]
    def full(v,rows):return {"type":"FULL","v":v,"rows":rows}
    def patch(v,parent,rows):return {"type":"PATCH","v":v,"parent":parent,"rows":rows}
    old=full("3.6",[put(a,1),put(b,2)])
    mid=patch("3.8","3.6",[put(b,4)])
    final=patch("3.10","3.8",[put(a,5)])
    rows=[final,old,mid];want=[[a,f"R{h+5}"],[b,f"R{h+4}"]]
    if state=="obsolete-gap":rows.append(patch("3.4","3.2",[put(a,9)]))
    if state=="sibling":rows.append(patch("3.9","3.6",[["DROP",b]]))
    if state=="required-gap":rows=[old,final];want=[["HOLD","UNKNOWN"]]
    if state=="independent-full":
        rows=[patch("3.8","3.7",[put(b,7)]),full("3.10",[put(b,8)])];want=[[b,f"R{h+8}"]]
    if state=="branch-full":rows.append(full("3.9",[put(b,7)]))
    return rows,[HEADER,*want]


def lineage(files):
    by_version={p["v"]:p for p in files}
    head=max(files,key=lambda p:tuple(map(int,p["v"].split("."))))
    chain=[];seen=set()
    while True:
        if head["v"] in seen:return [HEADER,["HOLD","UNKNOWN"]]
        seen.add(head["v"]);chain.append(head)
        if head["type"]=="FULL":break
        head=by_version.get(head["parent"])
        if head is None:return [HEADER,["HOLD","UNKNOWN"]]
    return import_rows(chain,"contract")


def replay():
    out=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"programme.csv"
        for i in range(len(EVENTS)):
            for state in STATES:
                files,wanted=inputs(i,state)
                for mode in ("contract","lineage"):
                    data=import_rows(files,"contract") if mode=="contract" else lineage(files)
                    with path.open("w",newline="",encoding="utf8") as f:csv.writer(f).writerows(data)
                    with path.open(newline="",encoding="utf8") as f:saved=list(csv.reader(f))
                    out.append({"event":EVENTS[i][0],"state":state,"mode":mode,"files":files,"expected":wanted,"saved":saved,"matched":same(saved,wanted)})
    return out


if __name__=="__main__":
    import sys
    path=HERE/"release-branches.json";rows=replay()
    if "--write" in sys.argv:path.write_bytes((json.dumps(rows,indent=2)+"\n").encode())
    else:assert rows==json.loads(path.read_bytes())
