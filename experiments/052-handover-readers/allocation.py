"""Reconstruct the final fair allocation, holding the unpaid status fixed."""
import argparse
from collections import Counter
import csv
import io
from pathlib import Path
import random
import sys

STUDY = Path(__file__).resolve().parent
SOURCE = STUDY.parent / "030-shift-handover"
sys.path.insert(0, str(SOURCE))
from handover import PLAN, ROOT, digest, read, request, save

ORIGINAL = "Lea takes the released table as her second. It remains unpaid. Confirm her paid table."
ALTERNATIVES = {"assigned": "Lea has two confirmed tables. The second remains unpaid.",
                "requested": "Lea has one confirmed, paid table. Her request for a second remains unconfirmed and unpaid."}
COUNT_RULE = "Report the number of tables assigned to each vendor, including an assigned table awaiting payment. A request without an assignment is not a confirmed table."


def build():
    item = PLAN["cases"]["fair"]
    base = item["final"]
    rolling = SOURCE / "runs/pilot/fair-handoff"
    previous = rolling / "note-11.txt"
    original = request(PLAN, "fair", "handoff", "final", rolling)
    direct = request(PLAN, "fair", "ledger", "final", SOURCE / "runs/pilot/fair-ledger")
    assert original.count(ORIGINAL) == 1
    cases, seq = {}, []
    for block in range(1, 9):
        group = []
        for mode in ("original", "defined", "chronology", "assigned", "requested"):
            entry = direct if mode == "chronology" else original
            if mode in ALTERNATIVES:
                entry = entry.replace(ORIGINAL, ALTERNATIVES[mode])
            assert entry.startswith(base + "\n\n")
            expected = [[f, ("1" if f == "tables_Lea" and mode == "requested" else v)] for f, v in item["expected"]]
            case = dict(input=entry[len(base)+2:], expected=expected)
            if mode == "defined":
                case["instruction_override"] = base + " " + COUNT_RULE
            if mode != "chronology":
                case.update(candidate=previous.relative_to(ROOT).as_posix(), candidate_sha256=digest(previous.read_bytes()))
            name = f"b{block:02}-{mode}"
            cases[name] = case
            group.append(name)
        random.Random(521110 + block).shuffle(group)
        seq.extend(group)
    return dict(model=PLAN["model"], effort=PLAN["effort"], kind="csv", instruction=base, cases=cases, sequence=seq)


def verify(write=False):
    plan = build()
    assert read(STUDY / "allocation.json") == plan
    runs = []
    for i, name in enumerate(plan["sequence"], 1):
        block, mode = name.split("-")
        folder = STUDY / "runs/allocation" / f"{i:02}-{name}"
        record = read(folder / "result.json")
        row = dict(run=folder.name, case=name, block=block, mode=mode, status=record["status"])
        runs.append(row)
        if mode in ("original", "chronology"):
            arm = "handoff" if mode == "original" else "ledger"
            original = read(SOURCE / "runs/pilot" / ("fair-" + arm) / "result.json")
            assert record["prompt_sha256"] == original["turns"]["final"]["prompt_sha256"]
        if row["status"] != "completed":
            assert row["status"] == "interrupted"
            continue
        raw = (folder / "response.txt").read_bytes()
        try:
            table = list(csv.reader(io.StringIO(raw.decode().strip()), strict=True))
        except csv.Error:
            table = []
        expected = plan["cases"][name]["expected"]
        whole = table[:1] == expected[:1] and Counter(map(tuple, table[1:])) == Counter(map(tuple, expected[1:]))
        assert whole == all(record["checks"].values())
        row.update(lea=[r[1] for r in table[1:] if len(r)==2 and r[0]=="tables_Lea"],
                   expected=dict(expected[1:])["tables_Lea"], whole=whole, response_sha256=digest(raw))
    data = dict(runs=runs)
    path = STUDY / "evaluations/allocation.json"
    if write:
        save(path, data)
    else:
        assert read(path) == data
    print(Counter((r["mode"], tuple(r.get("lea", [])), r.get("whole")) for r in runs))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("register", "write", "check"))
    action = ap.parse_args().action
    if action == "register":
        save(STUDY / "allocation.json", build())
    else:
        verify(action == "write")
