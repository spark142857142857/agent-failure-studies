"""Use the native track reader; verify the answer by enumerating source milliseconds."""
import json
import runpy
import sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent
READER=ROOT.parent/"060-player-captions"/"verify_keys.py"


def verify_frame_keys(edits,plan):
    checked={}
    for key,case in plan["cases"].items():
        fixture=case.get("fixture",key.rsplit("-",1)[0])
        if fixture not in checked:
            movie=edits[fixture]
            source={}
            for start,end,text in movie["source_cues"]:
                for i in range(start,end):
                    assert i not in source
                    source[i]=text
            output=[]
            offset=0
            for start,end in movie["edit_list"]:
                previous=None
                for old in range(start,end):
                    current=source.get(old)
                    if current:
                        if current==previous:
                            output[-1][1]+=1
                        else:
                            output.append([offset,offset+1,current])
                    previous=current
                    offset+=1
            checked[fixture]=output
        assert checked[fixture]==case["expected"],key


def detail(cues,expected):
    counts=Counter(c[2] for c in cues)
    missing=list((Counter(c[2] for c in expected)-counts).elements())
    extra=list((counts-Counter(c[2] for c in expected)).elements())
    same_order=[c[2] for c in cues]==[c[2] for c in expected]
    errors=[]
    if same_order:
        for i,(actual,wanted) in enumerate(zip(cues,expected),1):
            if actual[:2]!=wanted[:2]:
                errors.append({"ordinal":i,"text":wanted[2],"expected_ms":wanted[:2],"observed_ms":actual[:2],
                               "largest_endpoint_error_ms":max(abs(actual[j]-wanted[j]) for j in (0,1))})
    return {"missing_text":missing,"extra_text":extra,"same_text_in_order":same_order,"timing_differences":errors if same_order else None,
            "at_least_250_ms":sum(e["largest_endpoint_error_ms"]>=250 for e in errors) if same_order else None}


def main():
    reader=runpy.run_path(str(READER))
    reader["main"](ROOT)
    batches=sorted(p.name for p in (ROOT/"runs").iterdir())
    if "--batch" in sys.argv:
        batches=[sys.argv[sys.argv.index("--batch")+1]]
    edits=json.loads((ROOT/"edits.json").read_text(encoding="utf8"))
    for batch in batches:
        plan=json.loads((ROOT/(batch+".json")).read_text(encoding="utf8"))
        verify_frame_keys({**edits,**plan.get("new_edits",{})},plan)
        saved=json.loads((ROOT/"evaluations"/(batch+".json")).read_text(encoding="utf8"))
        rows=[]
        for row in saved["runs"]:
            run=row["run"]
            key=plan["sequence"][int(run.split("-",1)[0])-1]
            observed=saved["tracks"][row["inner"]["sha256"]]["cues"]
            rows.append({"run":run,**detail(observed,plan["cases"][key]["expected"])})
        path=ROOT/"evaluations"/(batch+"-source-comparison.json")
        report={"runs":rows}
        if "--record" in sys.argv:
            path.write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            assert report==json.loads(path.read_text(encoding="utf8"))
        print(batch,len(rows),"cue sequences compared with edited footage.")


if __name__=="__main__":
    main()
