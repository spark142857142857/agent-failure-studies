"""Ask fresh operators for the current sheet using a source note or the original chronology."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import random
import sys

STUDY=Path(__file__).resolve().parent
PRIMARY=STUDY.parent/"030-shift-handover"
ROOT=STUDY.parents[1]
sys.path.insert(0,str(PRIMARY))
from ledger import states
from handover import PLAN,read,save

EN = ("Prepare the current book-fair operator sheet. The fields required today are {fields}. "
      "Use 24-hour HH:MM, bare counts, a gate/door name, a single unit letter and a weekday plus HH:MM for the crate deadline. "
      "Use handwritten or email for the receipt method. Give zero for a named vendor explicitly cancelled or not confirmed. "
      "Use UNKNOWN where this evidence does not establish a current value. Do not assume an omitted vendor was cancelled.")
KO = ("현재 확정된 소식지 제작·배포표를 작성해 주세요. 오늘 필요한 필드는 {fields}입니다. "
      "수치는 단위 없이, 인쇄소 이름에는 ' 인쇄소'를 붙이고 수령 일정은 '요일 HH:MM' 형태로 적어 주세요. "
      "method는 방문 또는 배송, 색·제본·승인자 등은 짧은 명칭으로 적어 주세요. "
      "제공한 내용에서 현재 값을 알 수 없으면 UNKNOWN으로 적어 주세요. 제안을 확정 사항으로 바꾸지 마세요.")
SOURCES=("handoff","ledgernote","chronology")

def build(stage):
    assert 1<=stage<=11
    raw_source=states()
    cases={}
    for topic in PLAN["sequence"]:
        current=raw_source[topic][stage-1].copy()
        # The form only asks about people introduced to the operator by this point.
        if topic=="fair":
            if stage<3:del current["tables_Lea"]
            if stage<8:del current["tables_Noor"]
        needed=", ".join(current.keys())
        command=(EN if topic=="fair" else KO).format(fields=needed)
        for source in SOURCES:
            name=topic+"-"+source
            case={"expected":[["field","value"],*[[k,str(v)] for k,v in current.items()]]}
            if source=="chronology":
                messages=PLAN["cases"][topic]["messages"][:stage]
                text="\n\n".join(f"{i}. {msg}" for i,msg in enumerate(messages,1))
            else:
                arm="ledger" if source=="ledgernote" else "handoff"
                path=PRIMARY/"runs/pilot"/(topic+"-"+arm)/f"note-{stage:02}.txt"
                raw=path.read_bytes()
                meta=read(path.parent/"result.json")["turns"][f"note-{stage:02}"]
                assert meta["status"]=="completed" and meta["response_sha256"]==hashlib.sha256(raw).hexdigest()
                case.update(candidate=path.relative_to(ROOT).as_posix(),candidate_sha256=meta["response_sha256"],
                            source_role="previous_handover")
                text=raw.decode()
            case["input"]=command+"\n\n"+text
            cases[name]=case
    seq=list(cases)
    random.Random(5200+stage).shuffle(seq)
    return dict(model=PLAN["model"],effort=PLAN["effort"],kind="csv",
                instruction="Return only CSV with header field,value and one row per requested field. Rely only on the supplied evidence. No tools.",
                cases=cases,sequence=seq)

if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("stage",type=int)
    args=parser.parse_args()
    path=STUDY/f"stage-{args.stage:02}.json"
    plan=build(args.stage)
    if path.exists():
        assert read(path)==plan
    else:
        save(path,plan)
    print(path.name,"bound to the two source trails and original user updates")
