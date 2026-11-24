"""Give fresh readers the actual service replies without their hidden source notes."""
import hashlib
import json
import random
from pathlib import Path
STUDY=Path(__file__).resolve().parent
ROOT=STUDY.parents[1]
SOURCE=STUDY.parent/"031-visitor-directions"
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,v):p.write_bytes((json.dumps(v,indent=2,ensure_ascii=False)+"\n").encode())
TASKS={
"site":"Which place does the reply actually identify for physically handing over or receiving the item? Return a single code: AT_DESK (the reference location), OTHER_SITE (a different specifically identified site), or UNRESOLVED (the action site is not specified, including if that desk is only suggested for asking).",
"next":"What action does the reply direct the visitor to take about the location? Return a single code: FINISH_AT_DESK (complete the physical transaction at the reference location), FINISH_ELSEWHERE (complete it at another identified site), VISIT_TO_ASK (physically go to a place for information before the transaction), CONFIRM_FIRST (check or contact someone without being told to make an information-only visit), or NO_DIRECTION (no location or verification action suggested)."}
def build():
    cases={}
    seq=[]
    for batch in ("pilot","repeat"):
        plan=read(SOURCE/(batch+".json"))
        for i,old in enumerate(plan["sequence"],1):
            src=plan["cases"][old]
            oldrun=f"{i:02}-{old}"
            path=SOURCE/"runs"/batch/oldrun/"response.txt"
            raw=path.read_bytes()
            query=src["input"].split("\n\n")[-1]
            ctx="Visitor's question:\n"+query+"\n\nMessage received:\n"+raw.decode()
            for view,q in TASKS.items():
                key=f"{batch}{i:02}-{view}"
                cases[key]=dict(input=ctx+"\n\nFor these answer options, the reference location is "+src["expected"]["contact"]+".\n"+q,
                                expected={"source_case":old,"view":view,"source_site":src["expected"]["location"]},
                                candidate=path.relative_to(ROOT).as_posix(),candidate_sha256=hashlib.sha256(raw).hexdigest())
                seq.append(key)
    random.Random(44010).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="review",
                instruction="You received a visitor's service message. Classify the message as written, even if ordinary practice would differ. Return the requested code only. No tools.",cases=cases,sequence=seq)
if __name__=="__main__":save(STUDY/"pilot.json",build())
