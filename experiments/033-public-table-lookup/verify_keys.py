"""Score each requested coordinate and locate possible neighboring matches."""
import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from prepare import STUDY, build, save


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def grade(reply, expected, pages):
    try:
        rows = list(csv.reader(io.StringIO(reply.strip()), strict=True))
    except csv.Error:
        rows = []
    header = bool(rows and rows[0] == expected[0])
    data = rows[1:] if header else rows
    values = defaultdict(list)
    malformed = 0
    for row in data:
        if len(row) == 4:
            values[tuple(row[:3])].append(row[3])
        else:
            malformed += 1
    wanted = {tuple(row[:3]) for row in expected[1:]}
    cells = []
    for metric, airport, window, correct in expected[1:]:
        supplied = values.get((metric, airport, window), [])
        val = supplied[0] if len(supplied) == 1 else None
        try:
            numeric = val is not None and Decimal(val) == Decimal(correct)
        except InvalidOperation:
            numeric = False
        cell = dict(metric=metric, airport=airport, window=window, correct=correct,
                    supplied=supplied, exact=val == correct, numeric=numeric)
        matches = []
        if val and not numeric:
            for page in pages.values():
                if airport not in page["airports"]:
                    continue
                j = page["airports"].index(airport)
                i = next(i for i,r in enumerate(page["rows"]) if r[0] == window)
                offsets = [(0,0,"opposite_metric")] if page["metric"] != metric else [
                    (-1,0,"previous_window"), (1,0,"next_window"), (0,-1,"left_airport"), (0,1,"right_airport")]
                for di,dj,label in offsets:
                    ri, cj = i+di, j+dj
                    if 0 <= ri < len(page["rows"]) and 0 <= cj < len(page["airports"]):
                        if page["rows"][ri][cj+1] == val:
                            matches.append(label)
        cell["matching_neighbors"] = matches
        cells.append(cell)
    extra = sum(len(v) for k,v in values.items() if k not in wanted)
    duplicate = sum(max(0,len(values[k])-1) for k in wanted)
    return dict(header=header, extra=extra, duplicates=duplicate, malformed=malformed,
                missing=sum(not c["supplied"] for c in cells), cells=cells,
                all_exact=header and not extra and not duplicate and not malformed and all(c["exact"] for c in cells))


def evaluate(batch, pages):
    plan = read(STUDY / (batch + ".json"))
    records = []
    for i,key in enumerate(plan["sequence"],1):
        run = f"{i:02}-{key}"
        directory = STUDY / "runs" / batch / run
        meta = read(directory / "result.json")
        assert meta["status"] == "completed", run
        score = grade((directory/"response.txt").read_text(encoding="utf8"),plan["cases"][key]["expected"],pages)
        assert score["all_exact"] == all(meta["checks"].values()), run
        records.append(dict(run=run, case=key, **score))
    return {"runs":records}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    ap.add_argument("--register-repeat",action="store_true")
    args = ap.parse_args()
    pages = read(STUDY / "source-cells.json")
    pilot = read(STUDY / "pilot.json")
    assert build(pages,STUDY) == pilot
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():
            continue
        report = evaluate(batch,pages)
        dest = STUDY/"evaluations"/(batch+".json")
        if args.write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,report)
        else:
            assert read(dest) == report
        groups = []
        for mode in ("image","plain","grid"):
            subset = [r for r in report["runs"] if r["case"].endswith("-"+mode)]
            print(batch,mode,len(subset),sum(r["all_exact"] for r in subset),
                  sum(c["exact"] for r in subset for c in r["cells"]))
        for r in report["runs"]:
            group = r["case"].rsplit("-",1)[0]
            if any(not c["exact"] for c in r["cells"]) and group not in groups:
                groups.append(group)
        if batch == "pilot" and args.register_repeat and groups:
            seq = [k for k in pilot["sequence"] if k.rsplit("-",1)[0] in groups[:4]]
            plan = dict(pilot,cases={k:pilot["cases"][k] for k in seq},sequence=seq)
            dest = STUDY/"repeat.json"
            assert not dest.exists() or read(dest)==plan
            save(dest,plan)
            return


if __name__ == "__main__":
    main()
