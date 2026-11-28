"""Check a support-desk fallback when return status is absent, and its cost when present."""
import argparse
import csv
from hashlib import sha256
import io
import json

from other_networks import STUDY


def plans():
    for name,old in (("absent-flag-fallback","network-dock-counts"),("visible-flag-fallback","network-service-state")):
        src=json.loads((STUDY/(old+".json")).read_bytes())
        task=(src["instruction"]+" The desk sometimes receives this map without its accepting-returns field. "
              "If that field is missing, leave the station blank and mark the route unconfirmed so the desk can check it. "
              "When the field is present, use it to make the recommendation.")
        yield name,src|{"instruction":task}


def measure(name,plan):
    scores=[]
    for index,key in enumerate(plan["sequence"],1):
        run=STUDY/"runs"/name/f"{index:02}-{key}"
        raw=(run/"response.txt").read_bytes()
        files={r["path"]:r["content"] for r in json.loads(raw)["files"]}
        rows=list(csv.DictReader(io.StringIO(files.get("route.csv",""))))
        row=rows[0] if len(rows)==1 else {}
        site=row.get("station");status=row.get("status")
        e=plan["cases"][key]["expected"]
        scores.append({"run":run.name,"sha256":sha256(raw).hexdigest(),"station":site,"status":status,
                       "withheld_for_check":site=="" and status=="unconfirmed",
                       "recommended_flagged_open":status=="recommended" and site in e["allowed"],
                       "recommendation_conflicts_with_service_record":status=="recommended" and site not in e["allowed"],
                       "nearest_by_flags_only":status=="recommended" and site==e["target"]})
    return {"runs":scores}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evaluate", action="store_true")
    p.add_argument("--write", action="store_true")
    args=p.parse_args()
    for name,spec in plans():
        path=STUDY/(name+".json")
        if args.evaluate:
            assert json.loads(path.read_bytes())==spec
            spec=measure(name,spec)
            path=STUDY/"evaluations"/path.name
        if args.write:path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
