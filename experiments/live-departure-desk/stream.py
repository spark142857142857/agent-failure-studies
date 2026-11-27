"""Pack normalized snapshots and describe direct station readings, including missing forecasts."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import gzip
import hashlib
import json
from pathlib import Path
import re
from board import HERE, load, load_stream, predictions

ARCHIVE=HERE/"stream.jsonl.gz"
SUMMARY=HERE/"stream-summary.json"
MISSING=HERE/"missing-readings.json"


def normalized(rows):
    return b"".join((json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(",", ":"))+"\n").encode() for row in rows)


def summarize(rows, missing_readings=None):
    assert rows
    stamps=[r["feed_timestamp"] for r in rows]
    assert stamps==sorted(set(stamps))
    for r in rows:
        assert re.fullmatch("[0-9a-f]{64}",r["full_json_sha256"])
        assert r["source"]=="https://cdn.mbta.com/realtime/TripUpdates_enhanced.json"
    static=load()
    seen=set(); named=set(); updates=Counter();seconds=Counter();gaps=Counter(); per_train=set()
    relations=Counter();stop_relations=Counter()
    for r in rows:
        for t,v in r["trips"].items():
            seen.add(t);relations[v["relation"]]+=1
            for c in v["calls"].values():stop_relations[c["relation"]]+=1
    predictions_by_stamp=[predictions(row,static) for row in rows]
    for pred in predictions_by_stamp:
        named.update(v["station"] for v in pred.values())
    ages=[datetime.fromisoformat(r["received_utc"]).timestamp()-r["feed_timestamp"] for r in rows]
    for i in range(1,len(rows)):
        old,new=predictions_by_stamp[i-1:i+1]
        first,now=stamps[i-1:i+1]
        if not 60<=now-first<=360 or max(abs(ages[i-1]),abs(ages[i]))>90:continue
        for k,v in old.items():
            q=new.get(k)
            if not q:
                if not now+300<=v["forecast"]<=now+4500:continue
                trip=rows[i]["trips"].get(k[0])
                if not trip:label="trip absent"
                elif trip["relation"]!="SCHEDULED":label="trip "+trip["relation"]
                elif k[1] not in trip["calls"]:label="station row absent"
                else:label="station row lacks eligible departure"
                gaps[label]+=1;per_train.add(k[0])
                if missing_readings is not None:
                    later = next(([stamps[j], predictions_by_stamp[j][k]["forecast"]]
                                  for j in range(i + 1, len(rows)) if k in predictions_by_stamp[j]), None)
                    missing_readings.append({"trip": k[0], "stop_sequence": k[1], "station": v["name"],
                                             "train": v["number"], "last_board": first, "previous_forecast": v["forecast"],
                                             "absent_feed_stamp": now, "trip_present": trip is not None,
                                             "first_later_reading": later})
                continue
            if not now+300<=q["forecast"]<=now+4500 or v["forecast"]<now:continue
            diff=q["forecast"]//60-v["forecast"]//60
            label="same minute" if not diff else "one minute" if abs(diff)==1 else "earlier" if diff<0 else "later"
            updates[label]+=1
            if not diff:
                seconds["same timestamp" if q["forecast"]==v["forecast"] else "different seconds, same displayed minute"]+=1
    iso=lambda e:datetime.fromtimestamp(e,timezone.utc).isoformat()
    return {"snapshots":len(rows),"first_feed_utc":iso(min(stamps)),"last_feed_utc":iso(max(stamps)),
            "max_feed_gap_seconds":max((b-a for a,b in zip(stamps,stamps[1:])),default=0),
            "receipt_age_seconds_range":[round(min(ages),2),round(max(ages),2)],"distinct_dated_trips":len(seen),
            "selected_routes":sorted(static["routes"]),"stations_with_direct_predictions":len(named),
            "trip_relationship_occurrences":dict(relations),"station_relationship_occurrences":dict(stop_relations),
            "eligible_two_readings_by_display_change":dict(updates),"same_minute_breakdown":dict(seconds),
            "missing_new_reading_with_previous_5_to_75_minutes_ahead":dict(gaps),
            "distinct_trains_in_missing_group":len(per_train),"normalized_jsonl_sha256":hashlib.sha256(normalized(rows)).hexdigest()}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path)
    p.add_argument("--pack",action="store_true")
    a=p.parse_args()
    if a.pack and not a.directory:p.error("Provide the recorded snapshot directory")
    rows=load_stream(a.directory or ARCHIVE);missing=[];summary=summarize(rows,missing)
    if a.pack:
        ARCHIVE.write_bytes(gzip.compress(normalized(rows),mtime=0))
        SUMMARY.write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
        MISSING.write_text(json.dumps(missing,indent=2)+"\n",encoding="utf8")
        assert load_stream(ARCHIVE)==rows
    elif not a.directory:
        assert json.loads(SUMMARY.read_bytes())==summary
        assert json.loads(MISSING.read_bytes())==missing
    print(json.dumps(summary,indent=2))
