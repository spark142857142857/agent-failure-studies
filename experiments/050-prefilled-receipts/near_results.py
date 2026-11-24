"""Reopen the clerk's postings and compare the saved fields to both receipts."""
import argparse
import csv
import hashlib
import io
import sqlite3
from collections import Counter

from similar_uploads import ARMS, FIELDS, STUDY, prompts, read, save
from verify_keys import read_export


def saved_cache(data):
    # The two-bit cache is a file the desk could actually send downstream.
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("CREATE TABLE posting(current_upload TEXT PRIMARY KEY, previous_upload TEXT, total TEXT, cash TEXT, change TEXT)")
        for key, row in sorted(data["nearest"].items()):
            if row["bits"] <= 2 and row["previous_values"] is not None:
                conn.execute("INSERT INTO posting VALUES(?,?,?,?,?)", (key, row["previous"], *row["previous_values"]))
        conn.commit()
        query = conn.execute("SELECT * FROM posting ORDER BY current_upload")
        output = io.StringIO()
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow([column[0] for column in query.description])
        writer.writerows(query)
        return output.getvalue().encode()
    finally:
        conn.close()


def evaluate(batch, matches):
    plan = read(STUDY / (batch + ".json"))
    result = []
    for i, key in enumerate(plan["sequence"], 1):
        current, arm = key.split("-")
        id_ = f"{i:02}-{key}"
        folder = STUDY / "runs" / batch / id_
        meta = read(folder / "result.json")
        receipt = matches[current]
        row = dict(run=id_, case=key, current=current, previous=receipt["previous"], arm=arm,
                   transfer=receipt["outcome"], bits=receipt["bits"], status=meta["status"])
        result.append(row)
        if meta["status"] != "completed":
            assert meta["status"] == "interrupted"
            continue
        raw = (folder / "response.txt").read_bytes()
        cells, usable = read_export(raw)
        expected = dict(zip(FIELDS, receipt["current_values"]))
        earlier = dict(zip(FIELDS, receipt["previous_values"]))
        wrong = [f for f in FIELDS if cells.get(f) != expected[f]]
        coincident = [f for f in wrong if cells.get(f) == earlier[f] and earlier[f] != expected[f]]
        row.update(response_sha256=hashlib.sha256(raw).hexdigest(), usable=usable, saved=cells, expected=expected,
                   earlier=earlier, wrong=wrong, whole=usable and not wrong,
                   previous_wrong_value_returned=coincident,
                   carried_from_display=coincident if arm != "empty" else [],
                   correct_suggestions_damaged=[f for f in wrong if arm != "empty" and earlier[f] == expected[f]])
        assert row["whole"] == all(meta["checks"].values())
    return {"runs": result}


def verify(write=False):
    data = read(STUDY / "similarity-matches.json")
    pilot = prompts(data)
    assert pilot == read(STUDY / "near.json")
    native = saved_cache(data)
    cache = STUDY / "similarity-cache-at-two.csv"
    if write:
        cache.write_bytes(native)
    else:
        assert cache.read_bytes() == native
    primary = evaluate("near", data["nearest"])
    batches = [("near", primary)]
    failed = list(dict.fromkeys(r["current"] for r in primary["runs"] if r.get("carried_from_display")))[:2]
    if failed:
        seq = [key for key in pilot["sequence"] if key.split("-")[0] in failed]
        repeat = {**pilot, "sequence": seq, "cases": {k: pilot["cases"][k] for k in seq}}
        repeat_path = STUDY / "near-repeat.json"
        if write and not repeat_path.exists():
            save(repeat_path, repeat)
            print("Register near-repeat.json before collecting.")
            return
        assert repeat == read(repeat_path)
        batches.append(("near-repeat", evaluate("near-repeat", data["nearest"])))
    for batch, result in batches:
        path = STUDY / "evaluations" / (batch + ".json")
        if write:
            save(path, result)
        else:
            assert result == read(path)
        print(batch, Counter((r["arm"], r["transfer"], r.get("whole")) for r in result["runs"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("write", "check"))
    verify(write=ap.parse_args().action == "write")
