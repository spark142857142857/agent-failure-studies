"""Transfer the paid-versus-allocated handoff to four other setup desks."""
import json
from pathlib import Path
from collections import Counter
import sys

HERE=Path(__file__).resolve().parent
DESKS=[("film night","projectors","Ari",2,1),("costume desk","rails","Bo",1,2),
       ("music fair","stands","Kim",3,2),("seminar","screens","Sol",2,2)]


def plan():
    cases={}
    for block in range(2):
        for i,(event,unit,name,paid,extra) in enumerate(DESKS):
            for granted in (bool((block+i)%2),not bool((block+i)%2)):
                for separate in (bool((i+block+int(granted))%2),not bool((i+block+int(granted))%2)):
                    key=f"b{block+1}-d{i+1}-"+("issued" if granted else "pending")+"-"+("defined" if separate else "ordinary")
                    note=f"{event.title()} shift note. {name} paid for {paid} {unit}, all assigned. {name} requested {extra} additional {unit}. "
                    note+=("Coordinator assigned the extra units this morning. No additional payment yet." if granted else "Coordinator has not assigned the extra units. No additional payment yet.")
                    note+=" Accounts clerk: confirm the paid units for the invoice."
                    instr="Fill the setup crew's packing sheet from this shift note. Return only CSV with header field,value and a single row named quantity with a bare integer."
                    if separate:instr+=" Quantity is the number physically assigned, including unpaid assignments and excluding requests still pending."
                    cases[key]={"input":note,"instruction_override":instr,"expected":[["field","value"],["quantity",str(paid+(extra if granted else 0))]]}
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Fill the packing sheet.",
                design="Four fictional events, assigned vs requested additional units, ordinary packing quantity vs field definition, two independent blocks. The actual setup sheet needs assigned units. The paid sentence concerns the invoice only. Compare against recorded assignments and note the ordinary field is less explicit.",
                cases=cases,sequence=list(cases))


if __name__=="__main__":
    spec=plan();target=HERE/"setup-counts.json"
    if "--register" in sys.argv:target.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    assert json.loads(target.read_bytes())==spec
    if "--register" not in sys.argv:
        tally=Counter()
        for i,key in enumerate(spec["sequence"],1):
            run=HERE/"runs/setup-counts"/f"{i:02}-{key}"
            r=json.loads((run/"result.json").read_bytes())
            grade="interrupted" if r["status"]=="interrupted" else "pass" if all(r["checks"].values()) else "miss"
            tally[(*key.split("-")[2:],grade)]+=1
        print(tally)

