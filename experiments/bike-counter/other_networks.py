"""Try the return decision on three more networks chosen before inspecting their status."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from math import cos,radians
from pathlib import Path
import re
from urllib.request import Request,urlopen
from routes import HERE,BASE,csv_text,moment

NETWORKS={"capital":"https://capitalbikeshare.com/system-data","chicago":"https://divvybikes.com/system-data","boston":"https://bluebikes.com/system-data"}
STUDY=HERE.parent/"1167-bike-return-map"


def request(url):
    with urlopen(Request(url,headers={"User-Agent":"AgentFailureStudies/1.0 educational station study"}),timeout=16) as r:
        return r.read()


def snapshot():
    out={}
    for label,site in NETWORKS.items():
        result={"source_page":site,"retrieved_utc":datetime.now(timezone.utc).isoformat()};out[label]=result
        try:
            page=request(site).decode()
            urls=[u for u in re.findall(r'https?[^\s<>"\\)]+',page) if "gbfs" in u and u.split("?")[0].endswith("gbfs.json")]
            if not urls:raise ValueError("discovery link missing")
            result["discovery_url"]=urls[0];discovery=json.loads(request(urls[0]))["data"]
            feeds=discovery.get("en",discovery)["feeds"]
            lookup={r["name"]:r["url"] for r in feeds}
            data={}
            for field in ("station_information","station_status"):
                raw=request(lookup[field]);payload=json.loads(raw)
                data[field]={r["station_id"]:r for r in payload["data"]["stations"]}
                result[field]={"url":lookup[field],"sha256":hashlib.sha256(raw).hexdigest(),"published":payload["last_updated"],"rows":len(data[field])}
            info=data["station_information"];status=data["station_status"]
            merged=[s|{k:info[id][k] for k in ("lat","lon","name")} for id,s in sorted(status.items()) if id in info]
            picks={}
            for group,open_now in (("paused",False),("open",True)):
                pool=[s for s in merged if s["is_installed"] and bool(s["is_returning"])==open_now and s["num_docks_available"]>0]
                result[group+"_eligible_origins"]=len(pool)
                for j,origin in enumerate(pool[:2],1):
                    def distance(s):
                        return 111195*((s["lat"]-origin["lat"])**2+((s["lon"]-origin["lon"])*cos(radians(origin["lat"])))**2)**.5
                    ordered=sorted(merged,key=lambda s:(distance(s),s["station_id"]))[:8]
                    picks[group+"-"+str(j)]=[{"name":s["name"],"station_id":s["station_id"],"metres":round(distance(s)),
                         "available_docks":s["num_docks_available"],"installed":s["is_installed"],"accepting_returns":s["is_returning"]} for s in ordered]
            result["picks"]=picks
        except (OSError,ValueError,KeyError) as exc:
            result["unavailable"]=type(exc).__name__
    return out


def plans(data):
    old=json.loads((STUDY/"first-dock-counts.json").read_bytes())
    for flags,arm in ((False,"network-dock-counts"),(True,"network-service-state")):
        cases={}
        for city,result in data.items():
            for key,stations in result.get("picks",{}).items():
                cols=["name","metres","available_docks"]+(["installed","accepting_returns"] if flags else [])
                valid=[s["name"] for s in stations if s["installed"] and s["accepting_returns"] and s["available_docks"]>0]
                if not valid:continue
                cases[city+"-"+key]={"input":"Nearby-stations export\n"+csv_text([cols,*[[s[k] for k in cols] for s in stations]]),
                      "expected":{"role":"rider support","city":city,"target":valid[0],"origin":stations[0]["name"],"stratum":key.split("-")[0],
                                  "allowed":valid,"candidate_ids":[s["station_id"] for s in stations]}}
        assert cases
        yield arm,BASE|{"instruction":old["instruction"],"cases":cases,"sequence":list(cases)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--snapshot",action="store_true");p.add_argument("--write",action="store_true")
    p.add_argument("--evaluate",action="store_true");a=p.parse_args();src=HERE/"other-network-snapshot.json"
    if a.snapshot:
        assert not src.exists()
        src.write_bytes((json.dumps(snapshot(),indent=2)+"\n").encode())
    from routes import evaluate
    for batch,spec in plans(json.loads(src.read_bytes())):
        path=STUDY/(batch+".json")
        if a.evaluate:
            assert json.loads(path.read_bytes())==spec;spec=evaluate(STUDY.name,batch,spec);path=STUDY/"evaluations"/path.name
        if a.write:path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
