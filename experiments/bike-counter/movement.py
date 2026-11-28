"""Test attributions of inventory movement using independent station editions and known controls."""
import argparse
import hashlib
import json
from routes import HERE,BASE,outlets,moment,csv_text


def plans(left,right,label):
    movements={arm:{} for arm in ("latest-card","two-editions")}
    stock={arm:{} for arm in ("station-fields","vehicle-types")}
    for city in ("pdx","bkn"):
        initial,was=outlets(city,left);later,now=outlets(city,right)
        first={r["station_id"]:r for r in initial}
        updated=[r for r in later if r["station_id"] in first and r["is_renting"] and first[r["station_id"]]["is_renting"]]
        changing=[r for r in updated if r["num_bikes_available"]!=first[r["station_id"]]["num_bikes_available"]]
        steady=[r for r in updated if r["num_bikes_available"]==first[r["station_id"]]["num_bikes_available"]]
        for group,pool in (("changed",changing),("same",steady)):
            for n,r in enumerate(pool[:4],1):
                old=first[r["station_id"]]
                fields=["edition_utc","station_last_report_utc","station","bikes_available"]
                rows=[[moment(t),moment(v["last_reported"]),v["name"],v["num_bikes_available"]] for t,v in ((was,old),(now,r))]
                for arm in movements:
                    text=csv_text([fields,*(rows if arm=="two-editions" else rows[-1:])])
                    key=f"{city}-{group}-{n}"
                    movements[arm][key]={"input":f"Opening board: {moment(was)}. Current board: {moment(now)}.\n"+text,
                       "expected":{"role":"operations editor","city":city,"id":r["station_id"],"station":r["name"],
                           "opening":old["num_bikes_available"],"latest":r["num_bikes_available"],
                           "station_clock_unchanged":old["last_reported"]==r["last_reported"],"source_complete":arm=="two-editions"}}
        types=lambda r:{v["vehicle_type_id"]:v["count"] for v in r["vehicle_types_available"]}
        for group,eligible in (("electric-only",lambda d:d.get("2",0)>0 and not d.get("1",0)),
                               ("mixed",lambda d:d.get("2",0)>0 and d.get("1",0)>0),
                               ("empty",lambda d:sum(d.values())==0)):
            pool=[r for r in updated if eligible(types(r)) and sum(types(r).values())==r["num_bikes_available"]]
            for n,r in enumerate(pool[:3],1):
                t=types(r)
                for arm in stock:
                    packet=f"{r['name']}\nnum_bikes_available: {r['num_bikes_available']}\nnum_ebikes_available: {r['num_ebikes_available']}"
                    if arm=="vehicle-types":
                        packet+="\nAvailable by vehicle type: "+json.dumps({"pedal bicycles":t.get("1",0),"electric-assist bicycles":t.get("2",0)})
                    stock[arm][f"{city}-{group}-{n}"]={"input":packet,"expected":{"role":"rider information","station":r["name"],"id":r["station_id"],
                             "all":r["num_bikes_available"],"electric":t.get("2",0),"pedal":t.get("1",0)}}
    for arm,cases in movements.items():
        task=("Our morning desk wants the change in the displayed stock since the opening board. Send change.csv with columns station,stock_change. "
              "Use a signed integer for current stock minus opening stock. Use zero when the two readings agree and leave the amount blank if the opening count is unknown.")
        yield "1191-station-stock-change",label+"-"+arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)}
    for arm,cases in stock.items():
        task=("Complete the rider-help inventory from this GBFS station record. Send bikes.csv with columns total,pedal,electric, one row. "
              "Total is the full available fleet at the station. Pedal means a conventional bike without electric assist. Leave unavailable quantities blank.")
        yield "1192-bike-type-totals",label+"-"+arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("left",type=int);p.add_argument("right",type=int);p.add_argument("label")
    p.add_argument("--write",action="store_true");a=p.parse_args()
    for study,batch,spec in plans(a.left,a.right,a.label):
        out=HERE.parent/study/(batch+".json")
        if a.write:
            out.parent.mkdir(exist_ok=True);out.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
        else:assert json.loads(out.read_bytes())==spec
