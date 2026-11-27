"""Verify the frozen generators and supplementary reader checks without new model calls."""
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent


def run(script,*args):
    subprocess.run([sys.executable,str(script),*args],check=True)


def check_retries():
    for folder in ROOT.iterdir():
        number = folder.name.split("-", 1)[0]
        if not number.isdigit() or not 101<=int(number)<=150:
            continue
        for path in folder.glob("retry-*.json"):
            recovery=json.loads(path.read_bytes())
            batch=path.stem.removeprefix("retry-")
            original=json.loads((folder/(batch+".json")).read_bytes())
            interrupted=[r["case"] for f in sorted((folder/"runs"/batch).glob("*/result.json"))
                         if (r:=json.loads(f.read_bytes()))["status"]=="interrupted"]
            assert recovery["sequence"]==interrupted
            assert recovery["instruction"]==original["instruction"]
            assert all(case==original["cases"][k] for k,case in recovery["cases"].items())


if __name__=="__main__":
    run(HERE/"register.py","service_desks","shop_operations","record_analysis","editorial_decisions","visual_materials")
    run(ROOT/"121-pooled-service-rate/public_counts.py")
    run(ROOT/"129-ordered-funnel/programs.py")
    run(ROOT/"129-ordered-funnel/programs.py","--repeat")
    for batch in ("unicode","source-copy","unicode-explicit","source-copy-explicit"):
        run(ROOT/"139-three-way-copy/unicode_proofs.py",batch)
    run(ROOT/"142-offset-ruler/covered.py")
    run(ROOT/"150-posted-sign/print_window.py")
    check_retries()
    run(HERE/"summary.py")
