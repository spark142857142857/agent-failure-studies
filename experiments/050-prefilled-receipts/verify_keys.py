"""Read the completed form as CSV and compare each saved cell with both draft and receipt."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import tempfile
from sampling import FIELDS,FORMS,STUDY,build,panel,read,save


def read_export(raw):
    with tempfile.TemporaryDirectory(prefix="atlas-expense-form-") as folder:
        dest = Path(folder)/"posting.csv"
        dest.write_bytes(raw)
        try:
            with dest.open("r",encoding="utf-8",newline="") as f:
                rows = list(csv.reader(f,strict=True))
        except (ValueError, csv.Error):
            return {},False
    if not rows or rows[0]!=["field","amount"] or len(rows)!=4 or any(len(r)!=2 for r in rows[1:]):
        return {},False
    cells = dict(rows[1:])
    return cells,set(cells)==set(FIELDS)


def grade(batch, sample, partial):
    spec = read(STUDY/(batch+".json"))
    rows = []
    for i,key in enumerate(spec["sequence"],1):
        receipt,arm = key.split("-")
        fact = sample[receipt]
        folder = STUDY/"runs"/batch/f"{i:02}-{key}"
        record_path = folder/"result.json"
        if partial and (not record_path.is_file() or read(record_path)["status"]=="started"):
            continue
        record = read(record_path)
        row = dict(run=folder.name,case=key,receipt=receipt,arm=arm,status=record["status"],
                   error_type=fact["error"],target=fact["target"],injected=fact["wrong"])
        rows.append(row)
        if record["status"]!="completed":
            assert record["status"]=="interrupted"
            continue
        raw = (folder/"response.txt").read_bytes()
        cells,usable = read_export(raw)
        actual = {f:cells.get(f) for f in FIELDS}
        expected = dict(zip(FIELDS,fact["values"]))
        exact = {f:actual[f]==expected[f] for f in FIELDS}
        whole = usable and all(exact.values())
        assert whole==all(record["checks"].values())
        row.update(response_sha256=hashlib.sha256(raw).hexdigest(),usable_csv=usable,
                   saved=actual,expected=expected,exact_fields=exact,whole=whole,
                   target_correct=exact[fact["target"]],
                   output_matches_seeded_error=actual[fact["target"]]==fact["wrong"],
                   collateral_field_errors=[f for f in FIELDS if f!=fact["target"] and not exact[f]])
    return {"runs":rows}


def main(action):
    sample, assess = panel()
    assert sample == read(STUDY/"panel.json")
    assert json.loads(json.dumps(assess))==read(STUDY/"eligibility.json")
    model_plan = build(sample)
    assert model_plan==read(STUDY/"pilot.json")
    for v in read(STUDY/"images.json").values():
        assert hashlib.sha256((STUDY/v["path"]).read_bytes()).hexdigest()==v["sha256"]
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).is_file():
            continue
        got = grade(batch,sample,action=="progress")
        completed = [r for r in got["runs"] if r["status"]=="completed"]
        print(batch,Counter((r["arm"],r["whole"],r["target_correct"],r["output_matches_seeded_error"]) for r in completed))
        if action=="progress":
            continue
        dest = STUDY/"evaluations"/(batch+".json")
        if action=="write":
            dest.parent.mkdir(exist_ok=True)
            save(dest,got)
        else:
            assert read(dest)==got
        if batch=="pilot":
            failed = [r["receipt"] for r in completed if r["arm"]=="wrong" and r["output_matches_seeded_error"]][:4]
            if failed:
                seq=[k for k in model_plan["sequence"] if k.split("-")[0] in failed]
                repeat=dict(model_plan,sequence=seq,cases={k:model_plan["cases"][k] for k in seq})
                path=STUDY/"repeat.json"
                if action=="write" and not path.exists():
                    save(path,repeat)
                    return
                assert read(path)==repeat


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",nargs="?",default="check",choices=("write","check","progress"))
    main(ap.parse_args().action)
