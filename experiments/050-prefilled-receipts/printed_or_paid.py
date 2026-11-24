"""Repeat the observed unprinted-total posting and check the separate cashbook question."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import random

from similar_uploads import FIELDS, STUDY, eligible, read, save

RECEIPTS = ("v029", "v049", "v009", "v014")
MODES = ("original", "label", "cashbook")
RULE = "For the total field, transcribe a separately printed final total. A subtotal or cash less change does not supply a missing printed final total."
CASHBOOK = """Use the receipt for a net-cash ledger. Return only CSV with header field,amount and rows net_cash,cash,change. For net_cash subtract the printed change from the printed cash tender. If either operand is absent or unclear, use UNKNOWN for net_cash. Keep the cash and change fields as printed. Use NOT_PRINTED for an absent printed field and REVIEW if it is unclear. Enter signed whole rupiah without separators. No tools."""


def build():
    near = read(STUDY / "near.json")
    images = read(STUDY / "images.json")
    public = read(STUDY / "published.json")
    source = read(STUDY / "source-audit.json")
    blank = near["cases"]["v029-empty"]["input"]
    cases, sequence = {}, []
    for block in range(1, 9):
        order = []
        for receipt in RECEIPTS:
            printed = eligible(source[receipt], public[receipt])
            assert printed is not None
            total, cash, change = printed
            net = "UNKNOWN" if "NOT_PRINTED" in (cash, change) else str(int(cash) - int(change))
            for mode in MODES:
                key = f"b{block:02}-{receipt}-{mode}"
                fields = ("net_cash", "cash", "change") if mode == "cashbook" else FIELDS
                values = (net, cash, change) if mode == "cashbook" else (total, cash, change)
                if mode == "cashbook":
                    instruction = CASHBOOK
                    text = blank.replace("\ntotal,", "\nnet_cash,")
                else:
                    instruction = near["instruction"]
                    text = blank if mode == "original" else blank + "\n\n" + RULE
                image = images[receipt]
                cases[key] = dict(input=text, expected=[["field", "amount"],
                                  *[list(pair) for pair in zip(fields, values)]], images={image["path"]: image["sha256"]})
                if mode == "cashbook":
                    cases[key]["instruction_override"] = instruction
                order.append(key)
        random.Random(5430 + block).shuffle(order)
        sequence.extend(order)
    return dict(model=near["model"], effort=near["effort"], kind="csv", instruction=near["instruction"],
                cases=cases, sequence=sequence)


def verify(write=False):
    plan = build()
    assert plan == read(STUDY / "printed.json")
    runs = []
    for i, key in enumerate(plan["sequence"], 1):
        block, receipt, mode = key.split("-")
        folder = STUDY / "runs/printed" / f"{i:02}-{key}"
        record = read(folder / "result.json")
        case = plan["cases"][key]
        if key.endswith("v029-original"):
            original = read(STUDY / "runs/near/02-v029-empty/result.json")
            assert record["prompt_sha256"] == original["prompt_sha256"] and case["images"] == original["images"]
        row = dict(run=folder.name, case=key, receipt=receipt, mode=mode, block=block, status=record["status"])
        runs.append(row)
        if record["status"] != "completed":
            assert record["status"] == "interrupted"
            continue
        raw = (folder / "response.txt").read_bytes()
        try:
            table = list(csv.reader(io.StringIO(raw.decode().strip()), strict=True))
        except csv.Error:
            table = []
        expected = dict(case["expected"][1:])
        usable = (len(table) == 4 and table[0] == ["field", "amount"] and
                  all(len(r) == 2 for r in table[1:]) and {r[0] for r in table[1:]} == set(expected))
        cells = dict(table[1:]) if usable else {}
        row.update(response_sha256=hashlib.sha256(raw).hexdigest(), saved=cells, expected=expected,
                   whole=usable and cells == expected, focus_correct=cells.get(next(iter(expected))) == next(iter(expected.values())))
        assert row["whole"] == all(record["checks"].values())
    result = {"runs": runs}
    path = STUDY / "evaluations/printed.json"
    if write:
        save(path, result)
    else:
        assert read(path) == result
    print(Counter((r["receipt"], r["mode"], r.get("whole")) for r in runs))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("register", "write", "check"))
    action = ap.parse_args().action
    if action == "register":
        save(STUDY / "printed.json", build())
    else:
        verify(write=action == "write")
