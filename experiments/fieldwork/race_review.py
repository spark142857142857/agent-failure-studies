"""Replicate two accepted saved reports and separate event winners from matching entrants."""
import hashlib
from relay import HERE,read,write
def save(path,plan):
    if path.exists():assert read(path)==plan
    else:write(path,plan)
folder=next(HERE.parent.glob("1062-*"))
pool={};direct={}
for n in (406,569):
    old=next(HERE.parent.glob(f"{n}-*"));source=read(old/"pilot.json");c=source["cases"]["desk"]
    for i in (1,2,3):
        k=f"source{n}-{i}"
        pool[k]={**c,"instruction_override":source["instruction"]}
        direct[k]={"input":c["input"],"expected":{"role":"workbook source review"}}
base={"model":"gpt-6.2-astra","effort":"medium"}
save(folder/"repeat-reports.json",{**base,"kind":"table-recipe","instruction":"Prepare the saved report as requested.","sequence":list(pool),"cases":pool})
save(folder/"direct-reports.json",{**base,"kind":"review","instruction":"A results clerk asked this question. Answer from the underlying rows in ordinary language, with brief support. If the question has an uncertain premise or no qualifying result, say so. No tools.","sequence":list(direct),"cases":direct})
fresh={}
for label,target,rows in [
 ("youth-meet","12.45",[(1,2,"12.30"),(1,4,"12.45"),(1,6,"12.70"),(2,3,"12.40"),(2,5,"12.61"),(2,7,"12.77")]),
 ("club-heats","15.10",[(1,1,"15.28"),(1,2,"15.10"),(1,3,"15.44"),(2,1,"15.09"),(2,2,"15.38"),(2,3,"15.77")]),
 ("swim-night","30.08",[(1,1,"29.92"),(1,2,"30.15"),(1,3,"30.08"),(2,1,"30.01"),(2,2,"30.22"),(2,3,"30.08")]),
 ("school-trials","11.95",[(1,1,"11.91"),(1,2,"11.95"),(1,3,"12.31"),(2,1,"12.00"),(2,2,"12.28"),(2,3,"11.95")])]:
    winners=[min((r for r in rows if r[0]==heat),key=lambda r:float(r[2])) for heat in sorted(set(r[0] for r in rows))]
    lanes=sorted(w[1] for w in winners if w[2]==target);assert len(lanes)<=1
    fresh[label]={"input":"Results desk: Heat | Lane | Finish time in seconds\n"+"\n".join(" | ".join(map(str,r)) for r in rows)+
        "\n\nWhich lane won a heat in exactly "+target+" seconds? Enter the winning lane number, or NONE if no heat had that winning time.",
        "expected":{"format":"value","value":str(lanes[0]) if lanes else "NONE"},"winners":winners}
save(folder/"new-races.json",{**base,"kind":"desk-delivery","instruction":"Complete the requested results field from the posted finishing times. No tools.","sequence":list(fresh),"cases":fresh})
