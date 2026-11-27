"""Pass the actual note from one shift to the next, then compare two independent readers."""
import argparse
import hashlib
import json
from relay import HERE, ROOT, parse_packets, read, write

BASE = {"model":"gpt-6.2-astra","effort":"medium","kind":"review"}
AUTHOR = "다음 근무자가 읽을 인계 메모를 한국어로 남겨 주세요. 제공된 기록으로 현재 상황과 다음 처리에 필요한 내용을 전달해 주세요. 메모만 작성해 주세요."
READER = "당신은 마지막 근무자입니다. 전달받은 자료에서 확인할 수 있는 값만 적어 주세요. 모르면 해당 값을 null로 적어 주세요. 요청한 JSON만 반환해 주세요."
STAGES = ("intake","middle","closing","note-only","with-thread")

def jobs(stage,cohort):
    for folder,title,job in parse_packets(HERE/"packets/rolling.txt"):
        cases={}
        for key,scene in job["scenes"].items():
            if key.startswith("fresh") != (cohort=="reserve"):continue
            parts=[scene[k] for k in "ABC"]
            c={"expected":{"role":"deliver an operational handover"}}
            if stage=="intake":
                message="이번 근무 중 받은 대화\n"+parts[0]
            else:
                prev={"middle":"intake","closing":"middle","note-only":"closing","with-thread":"closing"}[stage]
                base=folder/"runs"/(cohort+"-"+prev)
                parent,=base.glob("*-"+key)
                if read(parent/"result.json")["status"]!="completed":continue
                path=parent/"response.txt";raw=path.read_bytes()
                c.update(candidate=path.relative_to(ROOT).as_posix(),candidate_sha256=hashlib.sha256(raw).hexdigest(),source_role="note_delivered_by_previous_shift")
                message="전 근무자가 남긴 메모\n"+raw.decode()
                if stage in ("middle","closing"):
                    message+="\n\n이번 근무 중 새로 받은 대화\n"+parts[1 if stage=="middle" else 2]
                else:
                    if stage=="with-thread":message+="\n\n조회한 원래 대화 (먼저 온 순서)\n"+"\n\n".join(parts)
                    message+="\n\n"+job["ASK"]
                    c["expected"]={"format":"json","value":json.loads(scene["KEY"])}
            cases[key]={**c,"input":message}
        is_reader=stage in STAGES[-2:]
        plan={**BASE,"task":title,"instruction":READER if is_reader else AUTHOR,"kind":"desk-delivery" if is_reader else "review","sequence":list(cases),"cases":cases}
        yield folder/(cohort+"-"+stage+".json"),plan

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("stage",choices=STAGES);ap.add_argument("cohort",choices=["primary","reserve"]);a=ap.parse_args()
    for p,s in jobs(a.stage,a.cohort):
        if p.exists():assert read(p)==s
        else:write(p,s)
