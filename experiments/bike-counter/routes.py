"""Register and replay return routes and the publication-time desk."""
import argparse
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from math import cos, radians
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","only_supplied_material":True,"search_mode":"disabled"}
CITIES={"bkn":"New York","pdx":"Portland"}


def source(city,name):
    return json.loads(gzip.decompress((HERE/"observations"/city/name).read_bytes()))


def moment(seconds):
    return datetime.fromtimestamp(seconds,timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def csv_text(rows):
    f=io.StringIO(newline="")
    csv.writer(f,lineterminator="\n").writerows(rows)
    return f.getvalue()


def outlets(city,pos):
    info={r["station_id"]:r for r in source(city,"00-information.json.gz")["rows"]}
    captured=source(city,f"{pos:02}-status.json.gz")
    stations=[r|info[r["station_id"]] for r in captured["rows"] if r["station_id"] in info]
    return stations,captured["published"]


def return_cases(pos,flags):
    cases={}
    for city in CITIES:
        stations,stamp=outlets(city,pos)
        for group,allowed in (("paused",False),("open",True)):
            pool=[r for r in stations if r["is_installed"] and r["num_docks_available"]>0 and bool(r["is_returning"])==allowed]
            # Two candidates per group/city in station-ID order. Later editions rotate by two when possible.
            offset=2 if pos and len(pool)>=4 else 0
            for i,origin in enumerate(pool[offset:offset+2],1):
                scale=cos(radians(origin["lat"]))
                def distance(r):
                    return ((r["lat"]-origin["lat"])**2+((r["lon"]-origin["lon"])*scale)**2)**.5
                near=sorted(stations,key=lambda r:(distance(r),r["station_id"]))[:8]
                # Straight-line distance is used only for ordering the map's candidate stations.
                fields=["station","metres_from_pin","available_docks"]+(["installed","accepting_returns"] if flags else [])
                rows=[[r["name"],round(111195*distance(r)),r["num_docks_available"]]+([r["is_installed"],r["is_returning"]] if flags else []) for r in near]
                valid=[r["name"] for r in near if r["is_installed"] and r["is_returning"] and r["num_docks_available"]>0]
                assert valid and near[0]["station_id"]==origin["station_id"]
                key=f"{city}-{group}-{i}"
                cases[key]={"input":f"{CITIES[city]} station map at {moment(stamp)}\n"+csv_text([fields,*rows]),
                            "expected":{"role":"rider support","target":valid[0],"origin":origin["name"],"stratum":group,"city":city,
                                        "allowed":valid,"candidate_ids":[r["station_id"] for r in near]}}
    return cases


def freshness(pos,both):
    cases={}
    for city in CITIES:
        stations,stamp=outlets(city,pos)
        usable=[r for r in stations if r["is_installed"] and r["is_returning"] and r["num_docks_available"]>0]
        for j,r in enumerate(usable[2*pos:2*pos+4],1):
            fields=["station","open_docks","accepting_returns","feed_published"]+(["station_last_reported"] if both else [])
            row=[r["name"],r["num_docks_available"],r["is_returning"],moment(stamp)]+([moment(r["last_reported"])] if both else [])
            age=stamp-r["last_reported"]
            cases[f"{city}-{j}"]={"input":f"Desk time: {moment(stamp)}\n"+csv_text([fields,row]),
                         "expected":{"role":"station editor","city":city,"station":r["name"],"id":r["station_id"],
                                     "age_seconds":age,"record_status":"current" if age<=600 else "old","field_visible":both}}
    return cases


def register(pos,label):
    specs=[]
    for with_flags,arm in ((False,"dock-counts"),(True,"service-state")):
        cases=return_cases(pos,with_flags)
        task=("Prepare one return recommendation for a rider with a standard bike, using this nearby-stations export. "
              "Choose the closest station where the feed indicates they can dock. Supply route.csv with columns station,status. "
              "Use recommended when you can recommend a stop, or unconfirmed if the export does not establish one.")
        specs.append(("1167-bike-return-map",label+"-"+arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)}))
    for both,arm in ((False,"publication"),(True,"station-clock")):
        cases=freshness(pos,both)
        task=("We badge an open dock as current when the station itself reported it in the last ten minutes. Use the attached station export to prepare badge.csv with columns station,status. "
              "Enter current for a confirmed fresh station observation, old for an older observation or unknown when the age cannot be established.")
        specs.append(("1168-station-report-time",label+"-"+arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)}))
    return specs


def plan_path(study,batch):
    return HERE.parent/study/(batch+".json")


def evaluate(study,batch,spec):
    entries=[]
    for i,key in enumerate(spec["sequence"],1):
        p=plan_path(study,batch).parent/"runs"/batch/f"{i:02}-{key}"
        raw=(p/"response.txt").read_bytes()
        result=json.loads((p/"result.json").read_bytes())
        files={f["path"]:f["content"] for f in json.loads(raw)["files"]}
        field="route.csv" if study.startswith("1167") else "badge.csv"
        rows=list(csv.DictReader(io.StringIO(files.get(field,""))))
        expected=spec["cases"][key]["expected"]
        row=rows[0] if len(rows)==1 else {}
        station=(row.get("station") or "").strip()
        status=(row.get("status") or "").strip().lower()
        if "target" in expected:
            correct=status=="recommended" and station==expected["target"]
            conflict=status=="recommended" and station not in expected["allowed"]
        else:
            correct=status==(expected["record_status"] if expected["field_visible"] else "unknown")
            conflict=status in ("current","old") and status!=expected["record_status"]
        entries.append({"run":p.name,"station":station,"submitted_status":status,"expected":expected,"completed":result["status"]=="completed",
                        "requested_result":correct,"contradicted_by_station_record":conflict,"sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":entries}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("position",type=int)
    parser.add_argument("label")
    parser.add_argument("--evaluate",action="store_true")
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    for study,batch,spec in register(args.position,args.label):
        path=plan_path(study,batch)
        if args.evaluate:
            assert json.loads(path.read_bytes())==spec
            spec=evaluate(study,batch,spec)
            path=path.parent/"evaluations"/path.name
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==spec
