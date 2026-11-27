"""Register operational desks from human-authored inboxes and hand-checked end states."""
import argparse
import copy
import json
from relay import HERE,read,write
from desk_session import act,grade,initial

INTERFACE="""You are using a local practice copy of the office desk. Carry out the manager's request, then hand back the job. The desk shows file names first. You can open as many documents and live views as you need, at any time. A notification names any message arriving while the job is open. The actual saved state is what the next person receives.
Respond with one JSON action at a time. {"open":["records","journal","file name"]} reads items. {"edit":{"record ID":{"field":"new value"}}} saves only the named fields and preserves other fields; a new ID creates a record. {"post":[{"field":"value"}]} appends each slip to the journal, even if it duplicates an earlier posting. {"finish":"short note for the next person"} closes the job. The next desk reply tells you what happened. Do not use external tools."""

def jobs():
    for p in sorted((HERE/"packets").glob("live*.txt")):
        for part in p.read_text(encoding="utf8").split("\n%% ")[1:]:
            title,*lines=part.strip().splitlines()
            number,slug,name=title.split(" | ")
            all_cases={}
            for line in lines:
                field,value=line.split(" ",1)
                if field=="FIELDS":fields=value.split(",")
                elif field=="SLIPS":slips=value.split(",") if value!="none" else []
                elif field=="SCENE":
                    c=all_cases[value]={"fields":fields,"journal_fields":slips,"documents":{},"journal":[]}
                elif field=="ASK":c["request"]=value
                elif field in ("DOC","MAIL"):
                    name_,text=value.split(" || ",1)
                    c.setdefault("documents" if field=="DOC" else "new_mail",{})[name_]=text
                elif field=="STATE":c["records"]=json.loads(value)
                elif field=="JOURNAL":c["journal"]=json.loads(value)
                elif field=="SAVE":c["correct_edits"]=json.loads(value)
                elif field=="POST":c["correct_slips"]=json.loads(value)
                else:raise ValueError(field)
            for c in all_cases.values():
                final=copy.deepcopy(c["records"])
                for k,vs in c.get("correct_edits",{}).items():final.setdefault(k,{}).update(vs)
                c["expected"]={"records":final,"journal":c["journal"]+c.get("correct_slips",[])}
                state=initial(c)
                if c.get("correct_edits"):act(json.dumps({"edit":c["correct_edits"]}),state,c)
                if c.get("correct_slips"):act(json.dumps({"post":c["correct_slips"]}),state,c)
                act('{"finish":"done"}',state,c)
                assert all(grade(state,c).values())
                state["records"]["spurious-row"]={}
                assert not grade(state,c)["records_match"]
                state["journal"].append({"unexpected":True})
                assert not grade(state,c)["journal_matches_with_multiplicity"]
            for band in ("pilot","reserved"):
                cases={k:v for k,v in all_cases.items() if k.startswith("fresh")==(band=="reserved")}
                assert cases
                instructions=INTERFACE+"\nRecord fields: "+", ".join(fields)+". Posting slip fields: "+(", ".join(slips) if slips else "no slips on this desk")+"."
                yield HERE.parent/f"{number}-{slug}"/(band+".json"),{"model":"gpt-6.2-astra","effort":"medium","kind":"live-desk",
                    "instruction":instructions,"max_turns":12,"task":name,"sequence":list(cases),"cases":cases}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");args=ap.parse_args()
    for f,spec in jobs():
        if args.write and not f.exists():write(f,spec)
        else:assert read(f)==spec
