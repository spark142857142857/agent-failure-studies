"""Check raw-file admission and separately inspect maps inside one complete code fence."""
import argparse
import csv
import io
import itertools
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def import_map(text, expected):
    reader=csv.DictReader(io.StringIO(text,newline=""),strict=True)
    try:
        if reader.fieldnames!=["card","keep"]:
            return {"admitted":False,"reason":"header"}
        rows=list(reader)
    except csv.Error:
        return {"admitted":False,"reason":"csv"}
    if any(set(row)!={"card","keep"} or row["keep"] not in expected for row in rows):
        return {"admitted":False,"reason":"invalid_row"}
    if Counter(row["card"] for row in rows)!=Counter(expected.keys()):
        return {"admitted":False,"reason":"incomplete_or_duplicate_cards"}
    mapping={r["card"]:r["keep"] for r in rows}
    pairs=list(itertools.combinations(mapping,2))
    return {"admitted":True,"canonical_map":mapping==expected,
            "false_merges":sum(mapping[a]==mapping[b] and expected[a]!=expected[b] for a,b in pairs),
            "false_splits":sum(mapping[a]!=mapping[b] and expected[a]==expected[b] for a,b in pairs)}


def evaluate(root=ROOT,batch_filter=None):
    all_rows={}
    for batch in sorted((root/"runs").iterdir()):
        if batch_filter and batch.name!=batch_filter:
            continue
        plan=json.loads((root/(batch.name+".json")).read_text(encoding="utf8"))
        windows={i:b["not_before_utc"] for b in plan.get("collection_blocks",[]) for i in b["positions"]}
        outcomes={}
        for pos,key in enumerate(plan["sequence"],1):
            run=f"{pos:02}-{key}"
            folder=batch/run
            result=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if pos in windows:
                assert datetime.fromisoformat(result["started_utc"])>=datetime.fromisoformat(windows[pos])
            if result["status"]=="interrupted":
                outcomes[run]={"status":"interrupted"}
                continue
            assert result["status"]=="completed"
            raw=(folder/"response.txt").read_bytes().decode("utf8")
            fence=re.fullmatch(r"\s*```[^\r\n]*\r?\n(.*?)\r?\n```\s*",raw,re.S)
            expected=dict(plan["cases"][key]["expected"][1:])
            outcomes[run]={"raw":import_map(raw,expected),"inner":import_map(fence[1] if fence else raw,expected)}
        all_rows[batch.name]=outcomes
    return all_rows


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    for batch,rows in evaluate(batch_filter=args.batch).items():
        data={"runs":[{"run":run,**r} for run,r in rows.items()]}
        path=ROOT/"evaluations"/(batch+".json")
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(data,indent=2)+"\n").encode())
        else:
            assert data==json.loads(path.read_text(encoding="utf8"))
        print(batch,len(rows),"attempts; raw and inner exact maps:",
              [sum(row.get(k,{}).get("canonical_map",False) for row in rows.values()) for k in ("raw","inner")])
