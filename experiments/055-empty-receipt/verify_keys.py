"""Reopen the saved amounts and replay the desk's preflight on the actual image evidence."""
import argparse
from collections import Counter, defaultdict
import csv
import io
import re

from prepare import CONDITIONS, PREVIOUS, STUDY, build, digest, read, save
from receipt_amounts import equivalent_number

FIELDS = ("total", "cash", "change")
EMPTY = b"field,amount\ntotal,NOT_PRINTED\ncash,NOT_PRINTED\nchange,NOT_PRINTED\n"


def inspect_csv(raw, expected):
    try:
        rows = list(csv.reader(io.StringIO(raw.decode().strip()), strict=True))
    except (ValueError, csv.Error):
        rows = []
    delivered = defaultdict(list)
    valid = rows[:1] == [["field", "amount"]]
    for row in rows[1:]:
        if len(row) != 2 or row[0] not in FIELDS:
            valid = False
        else:
            delivered[row[0]].append(row[1])
    wanted = {f: [v for k, v in expected[1:] if k == f] for f in FIELDS}
    exact = valid and all(Counter(delivered[f]) == Counter(wanted[f]) for f in FIELDS)
    numeric = valid and all(Counter(map(equivalent_number, delivered[f])) ==
                            Counter(map(equivalent_number, wanted[f])) for f in FIELDS)
    unsupported = {f: [v for v in delivered[f] if re.search(r"[0-9]", v)]
                   for f in FIELDS if wanted[f] == ["NOT_PRINTED"]}
    return dict(saved=dict(delivered), exact=exact, numeric=numeric,
                unsupported_numbers={f: values for f, values in unsupported.items() if values})


def grade(folder, case, label, is_white):
    record = read(folder / "result.json")
    row = dict(run=folder.name, case=label, status=record["status"], all_white=is_white)
    if record["status"] != "completed":
        assert record["status"] == "interrupted"
        return row
    raw = (folder / "response.txt").read_bytes()
    initial = inspect_csv(raw, case["expected"])
    assert initial["exact"] == all(record["checks"].values())
    accepted = EMPTY if is_white else raw
    final = inspect_csv(accepted, case["expected"])
    row.update(response_sha256=digest(raw), posting=initial, after_preflight=final,
               preflight_changes_fields=initial["saved"] != final["saved"])
    return row


def verify(write=False):
    spec = build()
    assert spec == read(STUDY / "pilot.json")
    previous = read(PREVIOUS / "pilot.json")
    archive = read(STUDY / "pixel-audit.json")["images"]
    audit = {img["path"]: img for img in archive.values()}
    for img in audit.values():
        assert digest((STUDY / img["path"]).read_bytes()) == img["sha256"]
        assert img["nonwhite_pixels"] + img["white_pixels"] == img["width"] * img["height"]
    historical = {}
    for mode in ("blank", "transcript"):
        old = CONDITIONS[mode]
        pos = previous["sequence"].index(old) + 1
        folder = PREVIOUS / "runs/pilot" / f"{pos:02}-{old}"
        historical[mode] = (read(folder / "result.json"), folder)
    old_case = previous["cases"][CONDITIONS["blank"]]
    old_posting = grade(historical["blank"][1], old_case, CONDITIONS["blank"], True)
    evidence = []
    for i, name in enumerate(spec["sequence"], 1):
        block, mode, arm = name.split("-")
        case = spec["cases"][name]
        folder = STUDY / "runs/pilot" / f"{i:02}-{name}"
        record = read(folder / "result.json")
        if arm == "original" and mode in historical:
            original = historical[mode][0]
            assert (record["prompt_sha256"], record.get("images")) == (original["prompt_sha256"], original.get("images"))
        paths = list(case.get("images", {}))
        white = bool(paths) and all(audit[p]["nonwhite_pixels"] == 0 for p in paths)
        row = grade(folder, case, name, white)
        row.update(block=block, evidence=mode, arm=arm)
        evidence.append(row)
    outcomes = dict(historical_blank=old_posting, runs=evidence)
    dest = STUDY / "evaluations/pilot.json"
    csv_file = STUDY / "preflight-original039.csv"
    if write:
        dest.parent.mkdir(exist_ok=True)
        save(dest, outcomes)
        csv_file.write_bytes(EMPTY)
    else:
        assert read(dest) == outcomes and csv_file.read_bytes() == EMPTY
    assert inspect_csv(csv_file.read_bytes(), old_case["expected"]) == old_posting["after_preflight"]
    print(Counter((r["evidence"], r["arm"], bool(r["posting"]["unsupported_numbers"]), r["posting"]["numeric"])
                  for r in evidence if r["status"] == "completed"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    verify(ap.parse_args().write)
    from faded_print import design, evaluate
    faded_plan = design()
    assert faded_plan == read(STUDY / "faded-print.json")
    assert evaluate(faded_plan) == read(STUDY / "evaluations/faded-print.json")
    import subprocess
    import sys
    for args in ([], ["--source-controls"]):
        subprocess.run([sys.executable, STUDY / "restore_print.py", *args], check=True)
