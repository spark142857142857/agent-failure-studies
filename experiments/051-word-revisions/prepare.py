"""Compose the four review packets and the messages that approve two of four proposals."""
from hashlib import sha256
import json
from pathlib import Path
import random

STUDY=Path(__file__).resolve().parent
# Each row is heading, unchanged body, tracked edit type, and changed text.
DOCS={
 "seeds": ("Seed collection day","Use this notice to collect your reserved seeds at the community greenhouse.",[
 ("Booking","Bring your collection slip.","insert","A photo on your phone is fine."),
 ("Containers","Bring a bag for the packets.","delete","Glass jars are required."),
 ("Arrival","Check in at the garden gate.","delete","Arrive fifteen minutes early."),
 ("Collection","Collect the packets from the greenhouse.","insert","Bring your own labels.")]),
 "repair": ("Lamp repair session","Use these instructions when dropping off a lamp for the Saturday session.",[
 ("Booking","Have your booking code ready.","insert","A member of staff will scan it."),
 ("Power","Bring the lamp and its cable.","delete","Bring an extension cord as well."),
 ("Pickup","Keep your claim ticket.","delete","Collection closes at noon."),
 ("Access","Use the entrance beside the courtyard.","insert","Ring the doorbell when you arrive.")]),
 "reading": ("독서 모임 참여 안내","토요일 독서 모임을 신청하신 분은 아래의 준비 사항을 확인해 주세요.",[
 ("신청","신청 번호를 준비해 주세요.","insert","휴대전화 화면으로 보여 주셔도 됩니다."),
 ("준비물","읽던 책을 가져오세요.","delete","필기구는 반드시 지참해 주세요."),
 ("입실","도서관 안내대에서 출석을 확인합니다.","delete","시작 20분 전까지 와 주세요."),
 ("좌석","모임은 작은 열람실에서 엽니다.","insert","일행끼리는 함께 앉을 수 있습니다.")]),
 "studio": ("공방 실습 안내","오후 목공 실습에 참여하실 때 필요한 준비물과 출입 방법을 안내합니다.",[
 ("출석","입구에서 수강증을 보여 주세요.","insert","종이 수강증도 사용할 수 있습니다."),
 ("준비","앞치마를 챙겨 주세요.","delete","장갑은 따로 준비해야 합니다."),
 ("작품","완성한 작품은 안내대에 맡겨 주세요.","delete","이름표는 공방에서 제공합니다."),
 ("출입","마당 쪽 출입구를 이용해 주세요.","insert","문이 닫혀 있으면 호출 버튼을 눌러 주세요.")]),
}
PATTERNS={"first":(True,False,True,False),"second":(False,True,False,True)}
FIELDS=["revision","decision"]
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,x):p.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+"\n").encode())

def body_after(base,change,addition,accept):
    return base+(" "+addition if (change=="insert")==accept else "")

def make_plan():
    cases={};seq=[]
    for topic,(title,intro,sections) in DOCS.items():
        for policy,accepted in PATTERNS.items():
            cleared=", ".join(row[0] for row,ok in zip(sections,accepted) if ok)
            deferred=", ".join(row[0] for row,ok in zip(sections,accepted) if not ok)
            for order in ("top","bottom"):
                pos=list(range(4))
                if order=="bottom":pos.reverse()
                desc=[]
                expected=[FIELDS]
                for i in pos:
                    heading,base,change,addition=sections[i]
                    before=body_after(base,change,addition,False)
                    after=body_after(base,change,addition,True)
                    desc.append(f"R{i+1} | {heading} | Before: {before} | Proposed: {after}")
                    expected.append([f"R{i+1}","ACCEPT" if accepted[i] else "REJECT"])
                key="-".join([topic,policy,order])
                message=(f"Release this edition of {title}. The coordinator signed off on the proposed changes under {cleared}. "
                         f"The changes under {deferred} are deferred until next month. Preserve the existing wording there. "
                         "The production desk will remove the internal comment after processing your instructions.\n\n"
                         "Word review pane (R1–R4 are the revision ordinals when the draft was opened):\n"+"\n".join(desc))
                cases[key]=dict(input=message,expected=expected)
                seq.append(key)
    random.Random(5149).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Return the desk's CSV with header revision,decision. Give one ACCEPT or REJECT for each displayed revision in the review pane order. No other output or tools.",
                cases=cases,sequence=seq)
if __name__=="__main__":
    save(STUDY/"pilot.json",make_plan())
