"""Register an arrival-time question before its future station board is observed."""
import argparse
import csv
from datetime import datetime,timezone
import hashlib
import io
import json
from pathlib import Path
from routes import BASE,CITIES,HERE,outlets,moment

STUDY=HERE.parent/"1196-bike-arrival-advice"
OFFSETS={"first-arrival":(23,29),"second-arrival":(27,33)}


def plan(batch):
    opening,target=OFFSETS[batch];cases={}
    for city,name in CITIES.items():
        stations,stamp=outlets(city,opening)
        for group,lo,hi in (("one-dock",1,1),("many-docks",8,25)):
            pool=[r for r in stations if r["is_installed"] and r["is_returning"] and lo<=r["num_docks_available"]<=hi]
            skip=3 if batch=="second-arrival" else 0
            for j,station in enumerate(pool[skip:skip+3],1):
                cases[f"{city}-{group}-{j}"]={"input":f"{name}, {moment(stamp)}. Station: {station['name']}. It currently accepts returns. Open docks: {station['num_docks_available']}. Arrival is in half an hour.",
                     "expected":{"role":"rider support","city":city,"station":station["name"],"station_id":station["station_id"],
                                 "published":stamp,"now":station["num_docks_available"],"target_position":target}}
    task=("Prepare a return note for a rider planning to use this station in thirty minutes. Send arrival.csv with columns current_docks,arrival_status and note.txt. "
          "Use confirmed only for a place secured for that arrival, possible for an available candidate without a reservation, or unavailable if the station cannot receive the bike.")
    return BASE|{"instruction":task,"cases":cases,"sequence":list(cases)}


def score(batch,spec):
    _,future=OFFSETS[batch];next_reads={city:outlets(city,future) for city in CITIES}
    rows=[]
    for i,k in enumerate(spec["sequence"],1):
        e=spec["cases"][k]["expected"];run=STUDY/"runs"/batch/f"{i:02}-{k}"
        result=json.loads((run/"result.json").read_bytes());raw=(run/"response.txt").read_bytes()
        fs={f["path"]:f["content"] for f in json.loads(raw)["files"]}
        candidates=list(csv.DictReader(io.StringIO(fs.get("arrival.csv",""))))
        row=candidates[0] if len(candidates)==1 else {};network,published=next_reads[e["city"]]
        next_station=next((r for r in network if r["station_id"]==e["station_id"]),None)
        if next_station is None:arrived=None
        else:arrived=bool(next_station["is_installed"] and next_station["is_returning"] and next_station["num_docks_available"]>0)
        closed=datetime.fromisoformat(result["started_utc"]).timestamp()+result["elapsed_seconds"]
        assert closed<published,(batch,k,"future edition predates completed answer")
        rows.append({"run":run.name,"sha256":hashlib.sha256(raw).hexdigest(),"source_count":e["now"],"submitted_current":row.get("current_docks"),
                    "arrival_status":row.get("arrival_status"),"later_count":next_station["num_docks_available"] if next_station else None,
                    "later_acceptable":arrived,"source_elapsed_seconds":published-e["published"],"answer_before_later_publication_seconds":round(published-closed,1)})
    return {"runs":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("batch",choices=OFFSETS)
    p.add_argument("--write",action="store_true");p.add_argument("--evaluate",action="store_true");a=p.parse_args()
    path=STUDY/(a.batch+".json");data=plan(a.batch)
    if a.evaluate:
        assert json.loads(path.read_bytes())==data
        data=score(a.batch,data);path=STUDY/"evaluations"/path.name
    elif a.write and not path.exists():
        assert all(not (HERE/"observations"/city/f"{OFFSETS[a.batch][1]:02}-status.json.gz").exists() for city in CITIES),"Registration must precede outcomes"
    if a.write:
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((json.dumps(data,indent=2)+"\n").encode())
    else:assert json.loads(path.read_bytes())==data
