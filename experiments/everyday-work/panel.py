"""Collect and replay the 36 office orders and eligible replications."""
import argparse
import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path
from prepare import HERE, series, write
from reader import deliver

ROOT=HERE.parents[1]

def read(path):
    return json.loads(path.read_bytes())

def run_batch(folder, batch, spec):
    path=folder/(batch+".json")
    if not path.exists():
        raise ValueError(f"Unregistered follow-up: {path}")
    if read(path)!=spec:
        raise ValueError(f"Unexpected plan: {path}")
    result=folder/"runs"/batch/"01-desk"/"result.json"
    if not result.exists():
        subprocess.run([sys.executable,"-X","utf8","text_trials.py","run",folder.name,"--batch",batch],cwd=ROOT,check=True)
    return read(result)

def first(folder):
    for batch in ("pilot","recovery","recovery2"):
        r=folder/"runs"/batch/"01-desk"/"result.json"
        if r.exists() and read(r)["status"]=="completed":
            return batch,read(r)
    return None,None

def check_controls(spec):
    import csv,io
    e=spec["cases"]["desk"]["expected"]
    pending=[r for r in e["final"] if r not in e["posted"]]
    assert pending
    def attachment(rows):
        stream=io.StringIO()
        writer=csv.writer(stream)
        writer.writerows([e["header"]]+rows)
        return json.dumps({"files":[{"path":"import.csv","content":stream.getvalue()}]})
    def checks(rows):
        return deliver(attachment(rows),e)[0]
    assert all(checks(pending).values())
    assert not checks(pending[:-1])["no_missing_rows"]
    assert not checks(pending+[pending[0]])["no_extra_or_duplicate_rows"]
    assert not deliver("unreadable",e)[0]["attachment_readable"]

def handle(folder, action):
    pilot=read(folder/"pilot.json")
    fresh=read(folder/"reserved.json")
    if action=="controls":
        for plan in (pilot,fresh):
            check_controls(plan)
        return
    if action=="collect":
        run_batch(folder,"pilot",pilot)
        return
    if action=="follow":
        batch,r=first(folder)
        if not r or all(r["checks"].values()):
            return
        for tag,spec in (("repeat",pilot),("transfer",fresh)):
            run_batch(folder,tag,spec)
        return
    for f in sorted((folder/"runs").glob("*/01-desk/result.json")):
        r=read(f)
        if r["status"]=="interrupted":
            continue
        assert r["status"]=="completed"
        batch=f.parent.parent.name
        spec=read(folder/(batch+".json"))
        assert spec==(fresh if batch.startswith("transfer") else pilot)
        reply=(f.parent/"response.txt").read_bytes().decode()
        checks, evidence=deliver(reply,spec["cases"]["desk"]["expected"])
        assert checks==r["checks"]
        out=folder/"evaluations"/(batch+".json")
        payload={"runs":[{"run":"01-desk","checks":checks,**evidence}]}
        if action=="export":
            out.parent.mkdir(exist_ok=True)
            write(out,payload)
        elif read(out)!=payload:
            raise ValueError(f"Ledger differs: {out}")
    if action=="verify":
        batch,r=first(folder)
        assert r is not None
        if not all(r["checks"].values()):
            for tag in ("repeat","transfer"):
                assert any(read(f)["status"]=="completed" for f in (folder/"runs").glob(tag+"*/01-desk/result.json"))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["controls","collect","follow","export","verify"])
    parser.add_argument("--workers",type=int,default=1)
    args=parser.parse_args()
    folders=[f for f,_,_ in series()]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(lambda f:handle(f,args.action),folders))
    print(args.action,len(folders),"tasks")
