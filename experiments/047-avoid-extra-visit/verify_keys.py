"""Pair writing conditions by service, supplied facts, and recipient interpretation."""
import argparse
from collections import Counter
from prepare import STUDY,read,save,write_plan,reader_plan

CODES={"site":{"AT_DESK","OTHER_SITE","UNRESOLVED"},"next":{"FINISH_AT_DESK","FINISH_ELSEWHERE","VISIT_FOR_CHECK","CONFIRM_FIRST","NO_DIRECTION"}}
def read_codes(view):
    batch="reader-"+view
    spec=reader_plan(view)
    assert read(STUDY/(batch+".json"))==spec
    rows=[]
    by_case={}
    for i,key in enumerate(spec["sequence"],1):
        run=f"{i:02}-{key}"
        d=STUDY/"runs"/batch/run
        assert read(d/"result.json")["status"]=="completed"
        text=(d/"response.txt").read_bytes().decode().strip()
        val=text.strip("*. `\n").upper()
        val=val if val in CODES[view] else "INVALID"
        truth=spec["cases"][key]["expected"]
        expected_site={"same":"AT_DESK","other":"OTHER_SITE","missing":"UNRESOLVED","required":"UNRESOLVED"}[truth["state"]]
        expected_next={"same":"FINISH_AT_DESK","other":"FINISH_ELSEWHERE","missing":"CONFIRM_FIRST","required":"VISIT_FOR_CHECK"}[truth["state"]]
        wanted=expected_site if view=="site" else expected_next
        rows.append(dict(run=run,case=key,view=view,decision=val,expected=wanted,exact=val==wanted,literal_format=text==val,**truth))
        by_case[key]=val
    return {"runs":rows},by_case
def main(write):
    pilot=write_plan()
    assert pilot==read(STUDY/"pilot.json")
    merged={}
    for view in ("site","next"):
        data,merged[view]=read_codes(view)
        dest=STUDY/"evaluations"/("reader-"+view+".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,data)
        else:assert read(dest)==data
    rows=[]
    for i,key in enumerate(pilot["sequence"],1):
        run=f"{i:02}-{key}"
        assert read(STUDY/"runs/pilot"/run/"result.json")["status"]=="completed"
        rows.append(dict(run=run,case=key,site=merged["site"][key],next=merged["next"][key],**pilot["cases"][key]["expected"]))
    dest=STUDY/"evaluations/pilot.json"
    if write:save(dest,{"runs":rows})
    else:assert read(dest)=={"runs":rows}
    from travel_wording import measure
    assert read(STUDY/"travel-wording.json")==measure()
    for state in ("missing","same","other","required"):
        print(state,Counter((r["arm"],r["site"],r["next"]) for r in rows if r["state"]==state))
    if not write and (STUDY/"runs/repeat-writers").exists():
        from replication_results import measure as compare_readers
        from editorial import audit
        compare_readers(False)
        assert read(STUDY/"evaluations/editorial-comparison.json")==audit()
        from paired_actions import paired
        assert read(STUDY/"evaluations/repeat-matched.json")==paired()


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
