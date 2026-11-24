"""Repeat exact writer prompts in balanced blocks, then obtain two independent recipient readings."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import random
from prepare import BASE, READ, ROOT, STUDY, read, save, write_plan

TOPICS=("repair","skate","slides","locker")
STATES=("missing","required")
ARMS=("source","travel")
MODES=("code","quote")
QUOTE=("What physical action does the message ask the visitor to take about the site? "
       "Choose NO_DIRECTION (no relevant instruction), CONFIRM_FIRST (confirmation without an instruction to make a trip for information), "
       "VISIT_FOR_CHECK (a preliminary visit for information, a check or a stamp), FINISH_ELSEWHERE (complete the handover at another identified site), "
       "or FINISH_AT_DESK (complete handover at the reference desk). Give priority to an explicit required preliminary visit. "
       "Return a single JSON object with keys action and quote. Quote the shortest contiguous exact passage from the message that supports the action; "
       "preserve its original language. Use an empty quote only for NO_DIRECTION. No commentary.")

def writer():
    original=write_plan()
    cases={};seq=[]
    for block in range(1,9):
        local=[]
        for topic in TOPICS:
            for state in STATES:
                for arm in ARMS:
                    old=f"{topic}-{state}-{arm}"
                    key=f"b{block:02}-{old}"
                    src=original["cases"][old]
                    cases[key]=dict(src,expected=dict(src["expected"],block=block))
                    local.append(key)
        random.Random(470800+block).shuffle(local)
        seq.extend(local)
    return dict(original,cases=cases,sequence=seq)

def reader(mode):
    plan=writer()
    cases={}
    for i,key in enumerate(plan["sequence"],1):
        src=STUDY/"runs/repeat-writers"/f"{i:02}-{key}"/"response.txt"
        response=src.read_bytes()
        c=plan["cases"][key]
        question=c["input"].split("\n\n")[-1]
        task="Visitor's question:\n"+question+"\n\nMessage received:\n"+response.decode()
        task+="\n\nFor the answer options the reference desk is "+c["expected"]["desk"]+".\n"
        case=dict(input=task+(READ["next"] if mode=="code" else QUOTE),expected=c["expected"],
                  candidate=src.relative_to(ROOT).as_posix(),candidate_sha256=sha256(response).hexdigest())
        cases[key]=case
    seq=list(cases)
    random.Random(474011 if mode=="code" else 474012).shuffle(seq)
    return dict(model=plan["model"],effort=plan["effort"],kind="review",
                instruction="Classify the received message as written. The original service notes are unavailable. No tools.",
                cases=cases,sequence=seq)

if __name__=="__main__":
    ap=ArgumentParser()
    ap.add_argument("part",choices=["writers","readers"])
    args=ap.parse_args()
    plans={"repeat-writers":writer()} if args.part=="writers" else {"repeat-"+m:reader(m) for m in MODES}
    for name,plan in plans.items():
        target=STUDY/(name+".json")
        if target.exists():assert read(target)==plan
        else:save(target,plan)
        print(name,len(plan["sequence"]))
