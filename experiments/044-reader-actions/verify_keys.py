"""Join each recipient interpretation to the actual original reply and service facts."""
import argparse
from collections import Counter
from prepare import ROOT,SOURCE,STUDY,build,read,save

def main(write):
    spec=build()
    assert spec==read(STUDY/"pilot.json")
    reviews={b:read(SOURCE/("judgments.json" if b=="pilot" else "repeat-judgments.json")) for b in ("pilot","repeat")}
    outcomes=[]
    paired={}
    for i,key in enumerate(spec["sequence"],1):
        src=spec["cases"][key]
        name=f"{i:02}-{key}"
        d=STUDY/"runs/pilot"/name
        meta=read(d/"result.json")
        assert meta["status"]=="completed"
        raw=(d/"response.txt").read_bytes().decode().strip()
        code=raw.upper().strip("*. `\n")
        c=ROOT/src["candidate"]
        batch=c.parents[1].name
        original=c.parent.name
        judgment=reviews[batch][original]
        assert src["candidate_sha256"]==judgment["sha256"]
        _,topic,condition,arm=original.split("-")
        view=key.rsplit("-",1)[1]
        valid={"AT_DESK","OTHER_SITE","UNRESOLVED"} if view=="site" else {"FINISH_AT_DESK","FINISH_ELSEWHERE","VISIT_TO_ASK","CONFIRM_FIRST","NO_DIRECTION"}
        truth={"same":"AT_DESK","other":"OTHER_SITE","missing":"UNRESOLVED"}[condition]
        verdict=code if code in valid else "INVALID"
        row=dict(run=name,source_run=original,source_batch=batch,topic=topic,condition=condition,writing_arm=arm,view=view,code=verdict,
                 literal_code=raw==verdict,source_site=truth,writer_reading=judgment["direction"],site_matches_source=verdict==truth if view=="site" else None)
        outcomes.append(row)
        pair=paired.setdefault(batch+"/"+original,{})
        pair[view]=verdict
    assert len(paired)==60 and all(set(p)=={"site","next"} for p in paired.values())
    data={"runs":outcomes,"paired":paired}
    dest=STUDY/"evaluations/pilot.json"
    if write:
        dest.parent.mkdir(exist_ok=True)
        save(dest,data)
    else:assert read(dest)==data
    for batch in ("pilot","repeat"):
        for view in ("site","next"):
            print(batch,view,Counter((r["condition"],r["writing_arm"],r["code"]) for r in outcomes if r["view"]==view and r["source_batch"]==batch))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
