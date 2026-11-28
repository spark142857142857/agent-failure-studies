"""Run the pinned FinQA numerical evaluator on the submitted programs and the published keys."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
from register import HERE

ENGINE_SHA="845cd131cab843eceff256cf6d392978cc470a7da4a80107beb56027fdca5c13"
STUDY=HERE.parent/"1189-answer-key-execution"
# Independent arithmetic from the published tables; 148 uses the same-investment chart baseline.
MANUAL={0:5829-5735,1:round(8.1/56,5),148:"yes",260:round((1636-5205)/5205,5),
        298:round((104+61+73)/3,5),706:27+37+14,999:round((558368-506032)/506032,5)}


def collect(source,dataset):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==ENGINE_SHA
    tables=json.loads((HERE/"numerical-panel.json").read_bytes())
    assert hashlib.sha256(dataset.read_bytes()).hexdigest()==tables["source_sha256"]
    original=json.loads(dataset.read_bytes())
    engine=runpy.run_path(str(source))
    plan=json.loads((STUDY/"calculations.json").read_bytes())
    rows=[]
    for i,k in enumerate(plan["sequence"],1):
        n=plan["cases"][k]["expected"]["index"];rec=original[n];qa=rec["qa"]
        raw=(STUDY/"runs/calculations"/f"{i:02}-{k}"/"response.txt").read_bytes()
        files={f["path"]:f["content"] for f in json.loads(raw)["files"]}
        program=files["calculation.txt"].strip()
        run=lambda s:engine["eval_program"](engine["program_tokenization"](s),rec["table"])
        invalid,num=run(program)
        invalid_ref,ref=run(qa["program"])
        assert invalid_ref==0 and ref==qa["exe_ans"]
        rows.append({"run":f"{i:02}-{k}","source_id":rec["id"],"program":program,"sha256":hashlib.sha256(raw).hexdigest(),
                    "valid_program":invalid==0,"executed":num,"published_answer":qa["answer"],"execution_target":ref,"cell_arithmetic":MANUAL[n],
                    "matches_cells":invalid==0 and num==MANUAL[n],"accepted_by_execution_metric":invalid==0 and num==ref})
    return {"engine_url":"https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/code/evaluate/evaluate.py",
            "engine_sha256":ENGINE_SHA,"runs":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("evaluator",type=Path);p.add_argument("dataset",type=Path);p.add_argument("--write",action="store_true")
    args=p.parse_args();data=collect(args.evaluator,args.dataset);output=STUDY/"evaluations/calculations.json"
    if args.write:
        output.parent.mkdir(exist_ok=True);output.write_bytes((json.dumps(data,indent=2)+"\n").encode())
    else:assert json.loads(output.read_bytes())==data
    for r in data["runs"][:7]:print(r["run"],r["executed"],r["execution_target"],r["matches_cells"],r["accepted_by_execution_metric"])
