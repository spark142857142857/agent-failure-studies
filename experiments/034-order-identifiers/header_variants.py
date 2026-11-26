"""Replay a strict, declared header contract before Excel performs any type inference."""
import csv
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path
from column_contract import HERE,contents,native

CANON={"order_id","batch_id","item","units"}
ALIASES={"order id":"order_id","lot id":"batch_id","product":"item","count":"units"}
STATES=("canonical","spelling","aliases","duplicate","absent","unregistered")
MODES=("permissive","strict","approved")


def headers(cols,state):
    if state=="canonical":return cols
    if state=="spelling":return [c.upper()+" " for c in cols]
    if state=="aliases":return [dict(order_id="Order ID",batch_id="Lot ID",item="Product",units="Count")[c] for c in cols]
    if state=="duplicate":return ["Lot ID" if c=="order_id" else c for c in cols]
    if state=="absent":return [c for c in cols if c!="batch_id"]
    return ["Customer Code" if c=="order_id" else c for c in cols]


def resolve(labels,mode):
    if mode=="permissive":return labels
    names=labels
    if mode=="approved":
        names=[s.strip().casefold() for s in labels]
        names=[ALIASES.get(s,s) for s in names]
    return names if len(names)==4 and set(names)==CANON else None


def replay(record=False):
    spec=json.loads((HERE/"column-contract.json").read_bytes());runs=[]
    app=None
    if record:
        import win32com.client
        app=win32com.client.DispatchEx("Excel.Application");app.Visible=False;app.DisplayAlerts=False;app.AutomationSecurity=3
    try:
        for idx,key in enumerate(spec["sequence"],1):
            if key not in ("pack1-layout1","pack2-layout3"):continue
            run=HERE/"runs/column-contract"/f"{idx:02}-{key}"
            original=list(csv.reader(io.StringIO((run/"response.txt").read_bytes().decode())))
            assert original==spec["cases"][key]["expected"]
            for state in STATES:
                labels=headers(original[0],state)
                keep=[i for i,k in enumerate(original[0]) if state!="absent" or k!="batch_id"]
                values=[[line[i] for i in keep] for line in original[1:]]
                valid=state in ("canonical","spelling","aliases")
                desired=[labels,*[[int(v) if original[0][col]=="units" else v for v,col in zip(r,keep)] for r in values]]
                for mode in MODES:
                    types=resolve(labels,mode);out={"case":key,"state":state,"mode":mode,"input_header":labels,"wanted":"import" if valid else "hold"}
                    out["action"]="hold" if types is None else "import"
                    if types is None:out["correct"]=not valid
                    else:
                        target=HERE/"header-workbooks"/f"{key}-{state}-{mode}.xlsx"
                        if record:
                            with tempfile.TemporaryDirectory() as tmp:
                                folder=Path(tmp);src=folder/"warehouse.csv"
                                with src.open("w",encoding="utf8",newline="") as stream:csv.writer(stream).writerows([labels,*values])
                                file=native(src,folder,types,app,"named");target.parent.mkdir(exist_ok=True);target.write_bytes(file.read_bytes())
                        seen=contents(target);out["saved"]=seen;out["sha256"]=hashlib.sha256(target.read_bytes()).hexdigest()
                        out["correct"]=valid and seen==desired
                    runs.append(out)
    finally:
        if app is not None:app.Quit()
    target=HERE/"header-variants.json"
    if record:target.write_bytes((json.dumps(runs,indent=2)+"\n").encode())
    else:assert json.loads(target.read_bytes())==runs


if __name__=="__main__":replay("--record" in sys.argv)
