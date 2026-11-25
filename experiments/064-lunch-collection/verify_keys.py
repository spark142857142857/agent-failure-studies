"""Audit every checkbox interior and the two source representations of each lunch order."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def counts_from_pixels(path,n):
    from PIL import Image
    with Image.open(path) as rgb:
        image=rgb.convert("L")
        assert image.size==(930,976)
        matrix=[]
        for r in range(n):
            row=[]
            mid=110+46*r+23
            for x in (418,615,813):
                crop=image.crop((x-8,mid-8,x+9,mid+9))
                row.append(sum(crop.histogram()[:80]))
            matrix.append(row)
        return matrix


def evaluate(batch,plan):
    outcomes=[]
    for pos,key in enumerate(plan["sequence"],1):
        run=f"{pos:02}-{key}"
        folder=ROOT/"runs"/batch/run
        result=json.loads((folder/"result.json").read_text(encoding="utf8"))
        if result["status"]=="interrupted":
            outcomes.append({"run":run,"status":"interrupted"})
            continue
        assert result["status"]=="completed"
        raw=(folder/"response.txt").read_text(encoding="utf8")
        fence=re.fullmatch(r"\s*```[^\r\n]*\r?\n(.*?)\r?\n```\s*",raw,re.S)
        content=fence[1] if fence else raw
        parsed=list(csv.reader(io.StringIO(content)))
        wanted=Counter(row[0] for row in plan["cases"][key]["expected"][1:])
        if not parsed or parsed[0]!=["name"] or any(len(r)!=1 for r in parsed[1:]):
            outcomes.append({"run":run,"status":"unrecognized_format"})
            continue
        actual=Counter(r[0] for r in parsed[1:])
        outcomes.append({"run":run,"status":"scored","fenced":bool(fence),"missing":sorted((wanted-actual).elements()),
                         "extra":sorted((actual-wanted).elements())})
    return {"runs":outcomes}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--pixels",action="store_true",help="Reread the PNGs with Pillow")
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    archive=ROOT/"pixel-audit.json"
    audit={} if args.pixels else json.loads(archive.read_text(encoding="utf8"))
    inventory=json.loads((ROOT/"inventory.json").read_text(encoding="utf8"))
    pilot=json.loads((ROOT/"pilot.json").read_text(encoding="utf8"))
    for name,sheet in inventory.items():
        for order,columns in [("meal-first",["Standard","Vegetarian","Collected"]),("pickup-first",["Collected","Standard","Vegetarian"])]:
            filename=name+"-"+order+".png"
            path=ROOT/"forms"/filename
            sha=hashlib.sha256(path.read_bytes()).hexdigest()
            if args.pixels:
                audit[filename]={"sha256":sha,"interior_dark_pixels":counts_from_pixels(path,len(sheet))}
            observed=audit[filename]
            assert observed["sha256"]==sha
            matrix=observed["interior_dark_pixels"]
            assert len(matrix)==len(sheet)
            wanted=[["name"]]
            text=pilot["cases"][f"{name}-{order}-typed"]["input"].splitlines()
            assert text[0].split(" | ")==["Name",*columns]
            for i,(r,row) in enumerate(zip(sheet,matrix)):
                assert len(row)==3 and all(n==0 or n>=20 for n in row)
                assert text[i+1].split(" | ")==[r["name"],*["checked" if n else "empty" for n in row]]
                marks=dict(zip(columns,[n>0 for n in row]))
                assert all(marks[k]==r[k] for k in columns)
                if marks["Vegetarian"] and not marks["Collected"]:
                    wanted.append([r["name"]])
            for arm in ("typed","scan"):
                assert pilot["cases"][f"{name}-{order}-{arm}"]["expected"]==wanted
    if args.record and args.pixels:
        archive.write_bytes((json.dumps(audit,indent=2)+"\n").encode())
    else:
        assert audit==json.loads(archive.read_text(encoding="utf8"))
    batches=[args.batch] if args.batch else sorted(p.name for p in (ROOT/"runs").iterdir())
    for b in batches:
        plan=json.loads((ROOT/(b+".json")).read_text(encoding="utf8"))
        result=evaluate(b,plan)
        path=ROOT/"evaluations"/(b+".json")
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            assert result==json.loads(path.read_text(encoding="utf8"))
        print(b,len(result["runs"]),"responses scored; the 16 original checkbox images match their typed inventories.")


if __name__=="__main__":
    main()
