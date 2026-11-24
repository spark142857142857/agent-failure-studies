"""Collect one balanced source block at a time during a finite working-day replication."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import subprocess
import sys
import time
import json
ROOT=Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def collect(study,start,interval,block_size):
    plan=read(study/"pilot.json")
    for i,key in enumerate(plan["sequence"],1):
        due=start.timestamp()+((i-1)//block_size)*interval*60
        while time.time()<due:
            time.sleep(min(25,max(0,due-time.time())))
        directory=study/"runs/pilot"/f"{i:02}-{key}"
        if directory.is_dir():
            previous=read(directory/"result.json")
            if previous["status"] in ("completed","interrupted"):continue
            raise RuntimeError(f"Inspect unfinished attempt before resuming: {directory.name}")
        subprocess.run([sys.executable,str(ROOT/"text_trials.py"),"run",study.name,"--position",str(i)],cwd=ROOT,check=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("experiment")
    ap.add_argument("--block-size",required=True,type=int)
    ap.add_argument("--start",required=True,help="ISO instant with UTC offset")
    ap.add_argument("--interval",type=int,default=65)
    args=ap.parse_args()
    start=datetime.fromisoformat(args.start.replace("Z","+00:00"))
    if start.utcoffset() is None or args.interval<0 or args.block_size<1:ap.error("Use a zoned timestamp and a nonnegative interval")
    collect(ROOT/"experiments"/args.experiment,start,args.interval,args.block_size)
