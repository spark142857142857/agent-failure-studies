"""Rebuild both requests and rescore the printed fields in each saved CSV."""
import argparse
from collections import Counter
import random
import sys

from screen import STUDY, PRIOR, digest, read, sample, save

sys.path.insert(0, str(PRIOR))
from form_csv import read_export

FIELDS = ("total", "cash", "change")


def plan_for(receipts, repeat=False):
    earlier = read(PRIOR / "printed.json")
    blank = earlier["cases"]["b01-v029-original"]["input"]
    label = earlier["cases"]["b01-v029-label"]["input"]
    images, audit = read(STUDY / "images.json"), read(STUDY / "readings.json")
    cases, sequence = {}, []
    for block in range(3 if repeat else 1):
        order = []
        for key in receipts:
            image = images[key]
            assert digest((STUDY / image["path"]).read_bytes()) == image["sha256"]
            expected = [["field", "amount"]] + [[f, audit[key][f]] for f in FIELDS]
            for arm, message in (("original", blank), ("label", label)):
                name = f"{key}-{arm}" if not repeat else f"{key}-{arm}-r{block + 1}"
                cases[name] = dict(input=message, expected=expected, images={image["path"]: image["sha256"]})
                order.append(name)
        random.Random(54001 + block).shuffle(order)
        sequence.extend(order)
    return dict(model=earlier["model"], effort=earlier["effort"], kind="csv",
                instruction=earlier["instruction"], cases=cases, sequence=sequence)


def collect_scores(batch, plan):
    rows = []
    for pos, case in enumerate(plan["sequence"], 1):
        name = f"{pos:02}-{case}"
        folder = STUDY / "runs" / batch / name
        receipt, arm, *_ = case.split("-")
        record = read(folder / "result.json")
        row = dict(run=name, case=case, receipt=receipt, arm=arm, status=record["status"])
        rows.append(row)
        if record["status"] != "completed":
            assert record["status"] == "interrupted"
            continue
        raw = (folder / "response.txt").read_bytes()
        saved, usable = read_export(raw)
        expected = dict(plan["cases"][case]["expected"][1:])
        correct = {f: usable and saved.get(f) == expected[f] for f in FIELDS}
        assert all(correct.values()) == all(record["checks"].values())
        row.update(saved=saved, expected=expected, usable=usable, correct=correct, response_sha256=digest(raw))
    return {"runs": rows}


def store_or_check(path, data, write):
    if write:
        save(path, data)
    else:
        assert data == read(path), path


def main(action):
    screened = read(STUDY / "screen.json")
    assert sample(screened["index"]) == {k: screened[k] for k in ("selected", "reasons")}
    selected = screened["selected"]
    audit = read(STUDY / "readings.json")
    assert set(audit) == set(selected) == set(read(STUDY / "images.json"))
    pilot = plan_for(selected)
    path = STUDY / "pilot.json"
    if action == "register":
        save(path, pilot)
        return
    assert read(path) == pilot
    write = action == "write"
    dest = STUDY / "evaluations"
    if write:
        dest.mkdir(exist_ok=True)
    primary = collect_scores("pilot", pilot)
    store_or_check(dest / "pilot.json", primary, write)
    from receipt_amounts import equivalent_number
    published = read(STUDY / "published.json")
    by_receipt = {key: {} for key in selected}
    for row in primary["runs"]:
        by_receipt[row["receipt"]][row["arm"]] = row
    paired = {}
    for key, arms in by_receipt.items():
        pub = published[key]
        field_rows = {}
        for field in FIELDS:
            value = audit[key][field]
            official = pub[field] or ["NOT_PRINTED"]
            agrees = None if value == "REVIEW" else [equivalent_number(value)] == [equivalent_number(x) for x in official]
            field_rows[field] = dict(printed=value, published=official, printed_agrees_published=agrees)
        paired[key] = dict(stratum=screened["index"][key]["stratum"], reading=audit[key]["reading"], fields=field_rows,
                           replies={arm: dict(run=row["run"], status=row["status"], saved=row.get("saved"),
                                              field_matches=row.get("correct")) for arm, row in arms.items()})
    store_or_check(dest / "paired-fields.json", paired, write)
    affected = list(dict.fromkeys(r["receipt"] for r in primary["runs"]
                   if r["status"] == "completed" and r["arm"] == "original" and
                   r["expected"]["total"] != "REVIEW" and not r["correct"]["total"]))[:4]
    print("Repeat receipts", affected)
    batches = [("pilot", primary)]
    if affected:
        repeat = plan_for(affected, repeat=True)
        path = STUDY / "repeat.json"
        if write and not path.exists():
            save(path, repeat)
            return
        assert read(path) == repeat
        scored = collect_scores("repeat", repeat)
        store_or_check(dest / "repeat.json", scored, write)
        batches.append(("repeat", scored))
    for batch, result in batches:
        print(batch, Counter((r["arm"], r.get("correct", {}).get("total")) for r in result["runs"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("register", "write", "check"), default="check", nargs="?")
    main(ap.parse_args().action)
