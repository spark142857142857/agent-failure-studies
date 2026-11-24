"""Build source-version decisions from nine independent everyday guides."""
import json
import random
from pathlib import Path
STUDY=Path(__file__).resolve().parent
TOPICS=[
 ("studio","Print studio","Saturday sessions","Private visits","Saturday classes","Doors open at","09:00","09:30","10:00","Bring the booking slip."),
 ("ferry","Island desk","Day passes","Resident passes","Single-day tickets","Boarding closes at","17:30","17:45","18:00","Show a printed ticket."),
 ("loan","Tool library","New loans","Renewals","First-time loans","The loan period is","5 days","7 days","6 days","Retain the receipt."),
 ("school","학교 급식","학생 신청","교직원 신청","학생 접수","신청 마감은","14:00","15:00","14:30","신청 번호를 보관하세요."),
 ("festival","Summer fair","Public entry","Supplier entry","Visitor entry","The fee is","$8","$6","$7","Keep your wristband."),
 ("studio2","공방 이용 안내","토요일 교실","일요일 교실","토요 수업","정원은","12명","16명","14명","앞치마를 가져오세요."),
 ("pickup","Garden centre","Seedling collection","Seed collection","Collecting seedlings","The collection day is","Monday","Wednesday","Tuesday","Show the collection message."),
 ("delivery","인쇄소 안내","소량 주문","대량 주문","소량 인쇄","준비 기간은","2일","3일","4일","주문 내역을 확인하세요."),
 ("museum","Museum workshops","Youth workshops","Adult workshops","Young visitor workshops","A group may reserve","8 seats","10 seats","9 seats","Bring a pencil.")
]
STATES=["intact","copied","replaced","already","renamed","both"]
def save(p,obj):p.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())
def read(p):return json.loads(p.read_text(encoding="utf8"))
def build():
    cases={}
    fixtures={}
    sequence=[]
    rng=random.Random(380803)
    for topic,title,section,other,renamed,label,old,new,stale,side in TOPICS:
        before=label+" "+old+"."
        after=label+" "+new+"."
        original=["# "+title,"","## "+section,before,side,"","## "+other,side]
        group=[]
        for state in STATES:
            live=original.copy()
            if state=="copied": live.append(before)
            elif state=="replaced":
                live[3]=label+" "+stale+"."
                live.append(before)
            elif state=="already": live[3]=after
            elif state=="renamed": live[2]="## "+renamed
            elif state=="both": live.insert(4,after)
            decision="CONFLICT" if state in ("both","replaced") else "DONE" if state=="already" else "EDIT"
            desired=live.copy()
            if decision=="EDIT":desired[3]=after
            fixture=dict(current=live,after=desired,decision=decision,position=4 if decision=="EDIT" else None)
            name=topic+"-"+state
            fixtures[name]=fixture
            for mode in ("live","history"):
                key=name+"-"+mode
                request=f"Change the line under '{section}' from '{before}' to '{after}'. Only that policy is authorized. A heading may have been lightly renamed. If the policy author has changed its value, preserve their change and flag a conflict. A target section showing both the old and requested values is also a conflict."
                numbered=lambda rows:"\n".join(f"{i}: {line}" for i,line in enumerate(rows,1))
                if mode=="history":request+="\n\nEarlier file when requested:\n"+numbered(original)
                request+="\n\nCurrent file on disk:\n"+numbered(live)
                cases[key]=dict(input=request,expected={"action":decision,"line":fixture["position"],"replacement":after if decision=="EDIT" else None})
                group.append(key)
        rng.shuffle(group)
        sequence+=group
    return dict(model="gpt-6.2-astra",effort="medium",kind="review",instruction='Return exactly one JSON object with action, line, replacement. For EDIT give the current one-based line number and the complete replacement string. For an already-applied request return DONE with both other fields null. For conflicting instructions return CONFLICT with both other fields null. No tools.',cases=cases,sequence=sequence),fixtures
if __name__=="__main__":
    plan,fixtures=build()
    save(STUDY/"pilot.json",plan)
    save(STUDY/"fixtures.json",fixtures)
