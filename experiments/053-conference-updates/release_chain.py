"""Compare complete programmes with change-only bulletins; reopen each resulting CSV."""
import csv
import io
import json
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
EVENTS=(("Ceramics","Wheel","Kiln","Glaze"),("Garden day","Seeds","Ponds","Trees"),("Jazz clinic","Reeds","Bass","Voice"),("Craft school","Paper","Loom","Dye"))
STATES=("full","patch","rebase","missing")
HEADER=["session","room"]


def packet(i,state):
    _,a,b,c=EVENTS[i]
    def up(k,n):return ["PUT",k,f"H{n+i*10}"]
    first={"v":"2.8","type":"FULL","rows":[up(a,1),up(b,2),up(c,3)]}
    second={"v":"2.9","type":"PATCH","parent":"2.8","rows":[up(b,4),["DROP",c]]}
    third={"v":"2.10","type":"PATCH","parent":"2.9","rows":[up(a,5)]}
    if state=="full":third={"v":"2.10","type":"FULL","rows":[up(a,5),up(c,6)]}
    if state=="rebase":second={"v":"2.9","type":"FULL","rows":[up(b,4)]}
    return [third,first] if state=="missing" else [third,first,second]


def expected(i,state):
    _,a,b,c=EVENTS[i];offset=i*10
    if state=="missing":return [HEADER,["HOLD","UNKNOWN"]]
    rows=[[a,f"H{5+offset}"]]
    rows.append([c,f"H{6+offset}"] if state=="full" else [b,f"H{4+offset}"])
    return [HEADER,*rows]


def import_rows(files,mode):
    ordered=sorted(files,key=lambda p:tuple(map(int,p["v"].split("."))))
    if mode=="latest_only":ordered=ordered[-1:]
    current={};last=None
    for p in ordered:
        if mode=="contract":
            if p["type"]=="FULL":current={}
            elif p["parent"]!=last:return [HEADER,["HOLD","UNKNOWN"]]
        for op,k,*val in p["rows"]:
            if op=="DROP":current.pop(k,None)
            else:current[k]=val[0]
        last=p["v"]
    return [HEADER,*[[k,v] for k,v in sorted(current.items())]]


def same(rows,key):
    return bool(rows) and rows[0]==key[0] and sorted(rows[1:])==sorted(key[1:])


def plan():
    cases={}
    for rep in range(2):
        pairs=[(i,s,arm) for i in range(4) for s in STATES for arm in ("ordinary","contract")]
        random.Random(53120+rep).shuffle(pairs)
        for i,state,arm in pairs:
            files=packet(i,state)
            case={"input":EVENTS[i][0]+" files in inbox order:\n"+json.dumps(files,ensure_ascii=False),"expected":expected(i,state)}
            if arm=="contract":case["reminder"]="Locate the newest complete baseline, then apply only its connected changes. Check the parent even if the remaining rows look plausible."
            cases[f"b{rep+1}-d{i+1}-{state}-{arm}"]=case
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Compile the currently released session list. Numeric dotted versions establish publication order. FULL replaces all earlier sessions. PATCH changes only named sessions and requires its exact parent. PUT replaces or inserts and DROP withdraws. If the newest state cannot be reconstructed, return just HOLD,UNKNOWN below the header. Return only CSV with header session,room; order of rows is immaterial. No tools.",design="Two independent blocks of four fictional desks and four release chains, with or without a processing reminder. Compare delivered CSV with manually specified end states. Separately export each chain with a latest-only importer, a cumulative importer that ignores FULL replacement, and a contract-aware importer; read their saved CSVs. Full and rebase have identical inbox structure but different replacement semantics. A missing parent requires HOLD.",cases=cases,sequence=list(cases))


def run(write=False):
    import tempfile
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"latest.csv"
        for i in range(4):
            for state in STATES:
                for mode in ("latest_only","cumulative","contract"):
                    with path.open("w",encoding="utf8",newline="") as f:csv.writer(f,lineterminator="\n").writerows(import_rows(packet(i,state),mode))
                    with path.open(encoding="utf8",newline="") as f:got=list(csv.reader(f))
                    rows.append({"desk":i+1,"state":state,"reader":mode,"matched":same(got,expected(i,state)),"saved":got})
                    if i==0:
                        example=HERE/"release-example"/f"{state}-{mode}.csv"
                        if write:example.parent.mkdir(exist_ok=True);example.write_bytes(path.read_bytes())
                        else:assert example.read_bytes()==path.read_bytes()
    return rows


if __name__=="__main__":
    spec=plan();target=HERE/"release-chain.json"
    if "--register" in sys.argv:target.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    else:
        assert json.loads(target.read_bytes())==spec
        rows=run("--write" in sys.argv);path=HERE/"release-chain-imports.json"
        if "--write" in sys.argv:path.write_bytes((json.dumps(rows,indent=2)+"\n").encode())
        else:assert json.loads(path.read_bytes())==rows
