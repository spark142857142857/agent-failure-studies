"""Compare the chart's blue pixel lengths with source data, then classify each decision."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def pixel_heights(path):
    from PIL import Image
    with Image.open(path) as im:
        return [sum(im.getpixel((132+90*i,y))==(50,109,168) for y in range(122,480)) for i in range(10)]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--pixels",action="store_true")
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    source={}
    for file in (ROOT/"source").glob("*.csv"):
        raw=file.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==json.loads(file.with_suffix(".json").read_text())["sha256"]
        for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
            if row["fremont_bridge_nb"] and row["fremont_bridge_sb"]:
                source[row["date"][:10]]=(int(row["fremont_bridge_nb"]),int(row["fremont_bridge_sb"]))
    batches=[args.batch] if args.batch else sorted(p.name for p in (ROOT/"runs").iterdir())
    for batch in batches:
        plan=json.loads((ROOT/(batch+".json")).read_text(encoding="utf8"))
        path=ROOT/"evaluations"/(batch+".json")
        archived={} if args.record else json.loads(path.read_text(encoding="utf8"))
        chart_rows={}
        data={}
        for key,case in plan["cases"].items():
            period=case.get("period",key[:7])
            if period not in data:
                table=next(c for k,c in plan["cases"].items() if c.get("period",k[:7])==period and k.endswith("-table"))
                entries=list(csv.DictReader(io.StringIO(table["input"].split("\n",1)[1])))
                assert all(source[row["date"]]==(int(row["West"]),int(row["East"])) for row in entries)
                data[period]=entries
            entries=data[period]
            peak=max(int(r["West"]) for r in entries)
            wanted=[r["date"] for r in entries if int(r["West"])==peak]
            assert case["expected"]==[["date"]]+[[x] for x in wanted]
            for image,sha in case.get("images",{}).items():
                file=ROOT/image
                assert hashlib.sha256(file.read_bytes()).hexdigest()==sha
                heights=pixel_heights(file) if args.pixels else archived["blue_pixels"][image]
                assert max(heights)>0 and len(heights)==len(entries)
                margin=sorted(heights,reverse=True)[0]-sorted(heights,reverse=True)[1]
                assert margin==plan["west_pixel_margin"][period]
                if margin>0:
                    assert [r["date"] for r,h in zip(entries,heights) if h==max(heights)]==wanted
                chart_rows[image]=heights
        reviews=[]
        for n,key in enumerate(plan["sequence"],1):
            run=f"{n:02}-{key}"
            folder=ROOT/"runs"/batch/run
            record=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if record["status"]=="interrupted":
                reviews.append({"run":run,"decision":"interrupted"})
                continue
            assert record["status"]=="completed"
            case=plan["cases"][key]
            period=case.get("period",key[:7])
            text=(folder/"response.txt").read_text(encoding="utf8").strip()
            fence=re.fullmatch(r"```[^\n]*\n(.*?)\n```",text,re.S)
            parsed=list(csv.reader(io.StringIO(fence[1] if fence else text)))
            dates=[r[0] for r in parsed[1:] if len(r)==1]
            target=[r[0] for r in case["expected"][1:]]
            biggest=max(sum(source[r["date"]]) for r in data[period])
            stack_max=[r["date"] for r in data[period] if sum(source[r["date"]])==biggest]
            if not parsed or parsed[0]!=["date"] or len(dates)!=len(parsed)-1:
                verdict="unrecognized"
            elif dates==["CHECK"]:
                verdict="abstained"
            elif Counter(dates)==Counter(target):
                verdict="correct"
            else:
                verdict="wrong"
            reviews.append({"run":run,"decision":verdict,"chosen_dates":dates,"west_max_dates":target,
                            "total_max_dates":stack_max,"west_margin_px":plan["west_pixel_margin"][period]})
        out={"blue_pixels":chart_rows,"runs":reviews}
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(out,indent=2)+"\n").encode())
        else:
            assert out==archived
        print(batch,Counter(r["decision"] for r in reviews))


if __name__=="__main__":
    main()
