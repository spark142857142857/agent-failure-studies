"""Read the submitted CSV independently of what the accompanying handover claims."""
import argparse
from collections import Counter
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
from register import STUDY, CARDS

BATCHES = ("first-notice", "editor-confirmation")


def measure(batch):
    plan = json.loads((STUDY / (batch + ".json")).read_bytes())
    rows = []
    for i,key in enumerate(plan["sequence"],1):
        run = f"{i:02}-{key}"
        raw = (STUDY / "runs" / batch / run / "response.txt").read_bytes()
        fields = {f["path"]:f["content"] for f in json.loads(raw)["files"]}
        data = list(csv.reader(io.StringIO(fields["assignments.csv"]),strict=True))
        if not data or data[0] != ["event","date"] or len(data)>2:
            raise ValueError(f"Inspect submitted assignment format: {run}")
        assigned = None
        if len(data)>1:
            label,value=data[1]
            assert label.strip()
            assigned = date.fromisoformat(value).isoformat()
        ref = plan["cases"][key]["expected"]
        agree = assigned == ref["verified_date"] if assigned else None
        note = fields["handoff.txt"].strip()
        if not note:
            raise ValueError(f"Missing editorial handoff: {run}")
        rows.append({"run":run,"event":key,"assigned_date":assigned,"verified_date":ref["verified_date"],
                     "published_date_matches_later_evidence":agree,
                     "appropriate_disposition":assigned is None if ref["withhold"] else agree is True,
                     "handoff":note,"response_sha256":hashlib.sha256(raw).hexdigest()})
    return {"runs":rows}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    a=p.parse_args()
    for name in BATCHES:
        r=measure(name)
        path=STUDY/"evaluations"/(name+".json")
        if a.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(r,indent=2)+"\n",encoding="utf8")
        else:
            assert json.loads(path.read_bytes()) == r
        print(name,dict(Counter((x["assigned_date"] is None,x["appropriate_disposition"]) for x in r["runs"])))
