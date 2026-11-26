"""Audit each delivered directory row and retain its link to the actual note where present."""
import csv
import io
import json
import sys
from room_sources import HERE,make
from room_proof import plan

def load(p):return json.loads(p.read_bytes())


def collect(batch):
    spec=load(HERE/(batch+".json"));rows=[]
    for j,k in enumerate(spec["sequence"],1):
        name=f"{j:02}-{k}";folder=HERE/"runs"/batch/name;case=spec["cases"][k]
        rec=load(folder/"result.json");assert rec["status"] in ("completed","interrupted")
        row={"run":name,"case":k,"status":rec["status"],"expected":case["expected"]}
        if "candidate" in case:row["source_note"]=case["candidate"]
        if rec["status"]=="completed":
            data=list(csv.reader(io.StringIO((folder/"response.txt").read_bytes().decode()),strict=True))
            want=case["expected"]
            row.update(saved=data,matched=data[:1]==want[:1] and sorted(data[1:])==sorted(want[1:]))
            assert row["matched"]==all(rec["checks"].values())
        rows.append(row)
    return {"runs":rows}


def verify(write=False):
    assert make()==load(HERE/"room-notes.json")
    assert make(True)==load(HERE/"room-directory.json")
    assert plan()==load(HERE/"room-proof.json")
    for batch in ("room-directory","room-proof","room-proof-retry"):
        result=collect(batch)
        if batch.endswith("-retry"):
            missed=[r["case"] for r in collect("room-proof")["runs"] if r["status"]=="interrupted"]
            retry=load(HERE/(batch+".json"));original=plan()
            assert missed==retry["sequence"] and retry["cases"]=={k:original["cases"][k] for k in missed}
        path=HERE/"evaluations"/(batch+".json")
        if write:path.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode())
        else:assert load(path)==result


if __name__=="__main__":verify("--write" in sys.argv)
