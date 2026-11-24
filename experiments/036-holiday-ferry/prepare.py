"""Issue matched rider questions with original rules or expanded service dates."""
import random
from datetime import datetime
from source import STUDY,DAYS,read,save

PAIRS=[("Boat-Long-South","Boat-Charlestown"),("Boat-Charlestown","Boat-Long-South"),
       ("Boat-Hingham","Boat-Rowes"),("Boat-Hull","Boat-Long"),
       ("Boat-Logan","Boat-Hingham"),("Boat-Long","Boat-Hull")]
HEADER=["departure","arrival"]
def active(data,svc,day):
    special={r["date"]:r["exception_type"] for r in data["exceptions"] if r["service_id"]==svc}
    if day in special: return special[day]=="1"
    rule=data["calendar"][svc]
    weekday=datetime.strptime(day,"%Y%m%d").strftime("%A").lower()
    return rule["start_date"]<=day<=rule["end_date"] and rule[weekday]=="1"

def candidates(data,origin,dest):
    rows=[]
    for tid,(_,svc,stops) in data["trips"].items():
        for i,a in enumerate(stops):
            if a[1]!=origin or a[4]!="0": continue
            for b in stops[i+1:]:
                if b[1]==dest and b[5]=="0":
                    rows.append((a[3][:5],b[2][:5],svc,tid))
    return sorted(rows)

def build(data):
    cases={}
    facts={}
    for k,(origin,dest) in enumerate(PAIRS,1):
        options=candidates(data,origin,dest)
        assert options
        dates={s:[d for d in DAYS if active(data,s,d)] for s in sorted({r[2] for r in options})}
        sample=sorted(set((t[0],t[1]) for t in options))
        for di,day in enumerate(DAYS):
            for strategy in ("depart","arrive"):
                # Vary exact bounds and non-boundary lookups across route pairs.
                pivot=sample[(len(sample)*(k%3+1))//4]
                t=pivot[0 if strategy=="depart" else 1] if k%2 else ("10:43" if strategy=="depart" else "17:37")
                feasible=[(a,b) for a,b,s,_ in options if day in dates[s] and (a>=t if strategy=="depart" else b<=t)]
                # If an arrival deadline is specified, leave as late as possible.
                choice=(min(feasible) if strategy=="depart" else max(feasible,key=lambda x:(x[0],-int(x[1].replace(":",""))))) if feasible else ("NONE","NONE")
                rule_lines=[]
                for svc in dates:
                    cal=data["calendar"][svc]
                    weekdays=[w[:3] for w in ("monday","tuesday","wednesday","thursday","friday","saturday","sunday") if cal[w]=="1"]
                    rule_lines.append(f"{svc}: {cal['start_date']} through {cal['end_date']} inclusive; weekly "+(",".join(weekdays) or "none"))
                    for r in data["exceptions"]:
                        if r["service_id"]==svc:rule_lines.append(("add " if r["exception_type"]=="1" else "remove ")+svc+" on "+r["date"])
                schedule="\nTimes below are local for the listed pair; no transfers.\ndeparture,arrival,service\n"+"\n".join(",".join(row[:3]) for row in options)
                question=("I can board at "+t+" or later; take the earliest departure." if strategy=="depart" else
                          "I need to arrive by "+t+" inclusive; take the latest possible departure.")
                prefix=f"Historical timetable exercise for {day}, {datetime.strptime(day,'%Y%m%d'):%A}. From {data['stops'][origin]} to {data['stops'][dest]}. "+question
                group=f"route{k}-{day}-{strategy}"
                facts[group]=dict(origin=origin,destination=dest,date=day,kind=strategy,bound=t,expected=list(choice))
                for mode,service in [("rules","Calendar rules; dated exceptions override weekly service.\n"+"\n".join(rule_lines)),
                                     ("dates","Active dates in this three-day extract.\n"+"\n".join(s+": "+(", ".join(v) or "none") for s,v in dates.items()))]:
                    cases[group+"-"+mode]=dict(input=prefix+"\n"+service+schedule,expected=[HEADER,list(choice)])
    seq=list(cases)
    random.Random(36241).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",instruction="Return only CSV with header departure,arrival and one row of HH:MM local times. Return NONE,NONE if no listed direct trip qualifies. Break equal departure times by earliest arrival. No tools.",kind="csv",cases=cases,sequence=seq),facts

if __name__=="__main__":
    plan,facts=build(read(STUDY/"ferry-source.json"))
    save(STUDY/"pilot.json",plan)
    save(STUDY/"questions.json",facts)
