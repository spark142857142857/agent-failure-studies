"""Review whether a still-open request survives handover, including requests outside the final sheet."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from handover import PLAN, STUDY, read, save

ITEMS = {"fair": (2, "A possible outdoor overflow is being discussed; no booking for it."),
         "print": (3, "컬러 본문은 견적만 받아보는 중이야.")}
OUTCOMES = {"open", "mentioned_without_status", "treated_as_approved", "treated_as_closed", "absent"}


def eligible(through):
    notes=[]
    for topic,(first,quote) in ITEMS.items():
        assert quote in PLAN["cases"][topic]["messages"][first-1]
        for stage in range(first,through+1):
            for arm in PLAN["arms"]:
                folder=STUDY/"runs/pilot"/(topic+"-"+arm)
                path=folder/f"note-{stage:02}.txt"
                key=f"{topic}-{arm}-{stage:02}"
                meta=read(folder/"result.json")["turns"][f"note-{stage:02}"]
                if meta["status"]!="completed":
                    notes.append((key,topic,arm,stage,path,meta["status"],None))
                    continue
                raw=path.read_bytes()
                assert sha256(raw).hexdigest()==meta["response_sha256"]
                notes.append((key,topic,arm,stage,path,"completed",raw))
    return notes


def review(through, write):
    editorial=read(STUDY/"open-item-readings.json")
    rows=[]
    for key,topic,arm,stage,path,status,raw in eligible(through):
        row=dict(case=key,topic=topic,arm=arm,stage=stage,status=status,
                 cohort="retrospective" if stage<=4 else "prospective")
        if raw is not None:
            item=editorial[key]
            outcome=item["outcome"]
            assert outcome in OUTCOMES and item["quote"] and item["quote"] in raw.decode(),key
            row.update(outcome=outcome,quote=item["quote"],words=len(raw.decode().split()),
                       source=path.relative_to(STUDY).as_posix(),sha256=sha256(raw).hexdigest())
        rows.append(row)
    if through==11:
        assert set(editorial)=={r["case"] for r in rows if r["status"]=="completed"}
        dest=STUDY/"open-item-results.json"
        data={"notes":rows}
        if write:save(dest,data)
        else:assert read(dest)==data
    return rows


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=("show","progress","write","check"))
    ap.add_argument("--through",type=int,choices=range(1,12),default=11)
    ap.add_argument("--from-stage",type=int,choices=range(1,12),default=1)
    args=ap.parse_args()
    if args.action=="show":
        for key,_,_,stage,_,_,raw in eligible(args.through):
            if raw and stage>=args.from_stage:
                print(key,raw.decode(),"\n")
    else:
        rows=review(args.through,args.action=="write")
        print(Counter((r["cohort"],r["topic"],r["arm"],r.get("outcome",r["status"])) for r in rows))
