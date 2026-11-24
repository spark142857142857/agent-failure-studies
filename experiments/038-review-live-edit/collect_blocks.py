"""Collect one balanced source block at a time during a finite working-day replication."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import subprocess
import sys
import time
from prepare import STUDY,read
ROOT=STUDY.parents[1]

def collect(start,interval):
    plan=read(STUDY/"pilot.json")
    for i,key in enumerate(plan["sequence"],1):
        due=start.timestamp()+((i-1)//12)*interval*60
        while time.time()<due:
            time.sleep(min(25,max(0,due-time.time())))
        directory=STUDY/"runs/pilot"/f"{i:02}-{key}"
        if directory.is_dir():
            previous=read(directory/"result.json")
            if previous["status"] in ("completed","interrupted"):continue
            raise RuntimeError(f"Inspect unfinished attempt before resuming: {directory.name}")
        subprocess.run([sys.executable,str(ROOT/"text_trials.py"),"run",STUDY.name,"--position",str(i)],cwd=ROOT,check=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",required=True,help="ISO instant with UTC offset")
    ap.add_argument("--interval",type=int,default=65)
    args=ap.parse_args()
    start=datetime.fromisoformat(args.start.replace("Z","+00:00"))
    if start.utcoffset() is None or args.interval<0:ap.error("Use a zoned timestamp and a nonnegative interval")
    collect(start,args.interval)
