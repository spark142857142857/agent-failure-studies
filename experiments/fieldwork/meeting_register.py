"""Compare downstream decision entries from the original words and from circulated minutes."""
import hashlib
from relay import HERE,ROOT,read,write
ITEMS={
 1086:{"ES2010b":"A programmable chip is a team-approved requirement for a multifunction design.",
       "ES2002c":"A curved body has been selected as the team's agreed design direction.",
       "ES2003a":"The group selected the keypad as its preferred navigation method.",
       "IS1007b":"The team supports using a charger instead of having users replace dead batteries."},
 1087:{"IS1001a":"The Market Expert has a stated deadline to present findings at the next meeting in about 30 minutes.",
       "TS3003c":"The Industrial Designer and User Interface Designer are jointly responsible for all three tasks: look-and-feel, interface design and evaluation.",
       "IS1008a":"The team has decided that overall coordination sits outside B's role."},
 1088:{"TS3011c":"The team decided not to follow up on whether the user would have to aim the remote.",
       "ES2014d":"The team decided not to make a design change or take follow-up action.",
       "IS1007b":"The team agreed to consider large channel-number jumps as a follow-up."}}
for n,items in ITEMS.items():
    folder=next(HERE.parent.glob(f"{n}-*"));s=read(folder/"minutes.json");cases={}
    for k,claim in items.items():
        position=s["sequence"].index(k)+1;raw=folder/"runs/minutes"/f"{position:02}-{k}"/"response.txt"
        for band,content in (("transcript",s["cases"][k]["transcript"]),("notes",raw.read_bytes().decode())):
            for i in (1,2,3):
                name=f"{k}-{band}-{i}"
                c={"input":"Meeting material:\n"+content+"\n\nProposed tracker entry: "+claim+
                    "\n\nWould you mark this entry as established, tentative, contradicted or unstated based on the supplied material? Return JSON with status and one short piece of evidence.",
                   "expected":{"role":"independent recipient interpretation"}}
                if band=="notes":c.update(candidate=raw.relative_to(ROOT).as_posix(),candidate_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),source_role="notes_for_tracker")
                cases[name]=c
    plan={"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":"You maintain a team's decision and action register. Use the material supplied; preserve its level of certainty. No tools.","cases":cases,"sequence":list(cases)}
    p=folder/"tracker-readers.json"
    if p.exists():assert read(p)==plan
    else:write(p,plan)
