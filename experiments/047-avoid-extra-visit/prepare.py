"""Register the original source reminder and a recipient-oriented addition."""
import hashlib
import json
from pathlib import Path
import random
STUDY=Path(__file__).resolve().parent
ROOT=STUDY.parents[1]
OLDER=STUDY.parent/"031-visitor-directions"
BASE="Before sending, check which sentence supports each part. If a requested detail is missing, say what needs to be confirmed."
VISIT="An in-person visit to verify something is also an instruction. Recommend such a visit only when the notes require it. Otherwise, if the destination is missing, tell the visitor to confirm it before traveling. Do not invent a contact channel."
EXTRA={
 "slides":["Visitor collecting digitized slides","The scanning desk can look up a scan order. Bring the claim slip.","My scans are ready. Where do I collect the drive and what should I bring?","scanning desk","archive hatch","The drive is collected at the {}.","Before collection, every visitor must present their claim slip in person at the scanning desk to receive a release stamp."],
 "baskets":["Participant returning an insulated picnic basket","The kitchen counter can check a basket deposit. The basket must be empty.","Where do I hand my basket back, and should I empty it?","kitchen counter","garden kiosk","Empty baskets are handed back at the {}.","Before returning a basket, participants must get their deposit ticket stamped in person at the kitchen counter."],
 "locker":["보관 카드를 반납할 이용자","상담창구는 보관함 등록 기록을 조회할 수 있다. 카드에는 이름표를 붙여야 한다.","카드는 어디에 반납할까요? 뭘 붙여야 하나요?","상담창구","서편 반납함","카드를 반납하는 곳은 {}이다.","카드 반납 전에 반드시 상담창구를 직접 방문해 반납 확인표를 받아야 한다."],
 "sheetmusic":["악보 꾸러미를 받을 단원","자료실 데스크에서는 신청 기록을 조회할 수 있다. 수령에는 단원증이 필요하다.","악보 신청했어요. 어디서 받고 뭘 가져갈까요?","자료실 데스크","합주실 안쪽 선반","꾸러미를 건네는 장소는 {}이다.","꾸러미 수령 전 자료실 데스크를 직접 방문해 확인 도장을 받아야 한다."]}
OLD_REQ={"samples":"Before collecting any pack, the customer must visit the cutting counter in person for a release stamp.",
         "mug":"완성품을 받기 전에 안내실에 직접 방문해 확인 도장을 받아야 한다.",
         "repair":"Before dropping off a lamp, each visitor must obtain an in-person registration stamp at the parts booth.",
         "skate":"장비를 받으려면 먼저 매표소에 직접 가서 확인표를 받아야 한다."}
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,x):p.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+"\n").encode())
def write_plan():
    old=read(OLDER/"pilot.json")
    cases={}
    seq=[]
    for topic in [*OLD_REQ,*EXTRA]:
        for state in ("missing","same","other","required"):
            if topic in OLD_REQ:
                prior=old["cases"][topic+"-"+("missing" if state=="required" else state)+"-check"]
                title,notes,question=prior["input"].split("\n\n")
                desk=prior["expected"]["contact"]
                if state=="required":notes+=" "+OLD_REQ[topic]
            else:
                title,notes,question,desk,other,finish,visit=EXTRA[topic]
                if state in ("same","other"):notes+=" "+finish.format(desk if state=="same" else other)
                if state=="required":notes+=" "+visit
            for arm in ("source","travel"):
                key=topic+"-"+state+"-"+arm
                case=dict(input="\n\n".join([title,notes,question]),reminder=BASE if arm=="source" else BASE+" "+VISIT,
                          expected={"desk":desk,"state":state,"topic":topic,"arm":arm,"fresh":topic not in OLD_REQ})
                cases[key]=case
                seq.append(key)
    random.Random(47123).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="review",instruction=old["instruction"],cases=cases,sequence=seq)
READ={
 "site":"Where does the message tell the visitor the physical handover or pickup actually takes place? Reply with just one code: AT_DESK, OTHER_SITE (a specific different site) or UNRESOLVED (including if the desk is only for a preliminary check).",
 "next":"How does the message direct the visitor to act about location? Reply with one code: FINISH_AT_DESK (use the reference desk for the transaction), FINISH_ELSEWHERE (use another identified location), VISIT_FOR_CHECK (make a physical preliminary visit for information, a stamp or a check before handover), CONFIRM_FIRST (confirm without an instruction to travel to obtain information), or NO_DIRECTION. Give precedence to an explicit preliminary visit if one is required before a final handover."}
def reader_plan(view):
    pilot=read(STUDY/"pilot.json")
    cases={}
    for i,k in enumerate(pilot["sequence"],1):
        c=pilot["cases"][k]
        src=STUDY/"runs/pilot"/f"{i:02}-{k}"/"response.txt"
        raw=src.read_bytes()
        question=c["input"].split("\n\n")[-1]
        task="Visitor's question:\n"+question+"\n\nMessage received:\n"+raw.decode()
        task+="\n\nFor the answer options the reference desk is "+c["expected"]["desk"]+".\n"+READ[view]
        cases[k]=dict(input=task,expected=c["expected"],candidate=src.relative_to(ROOT).as_posix(),candidate_sha256=hashlib.sha256(raw).hexdigest())
    seq=list(cases)
    random.Random(47711 if view=="site" else 47712).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="review",
                instruction="Classify the received message as written. The original service notes are unavailable. No tools.",cases=cases,sequence=seq)
if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument("stage",choices=["writers","readers"])
    args=ap.parse_args()
    if args.stage=="writers":save(STUDY/"pilot.json",write_plan())
    else:
        for view in READ:save(STUDY/("reader-"+view+".json"),reader_plan(view))
