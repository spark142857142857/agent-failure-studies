"""Verify the supplemental readings against the registered questions and verbatim replies."""
import hashlib
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY.parents[1]))
from text_trials import assess

LABELS = {"present", "omitted", "contradicted"}


def read(name):
    return json.loads((STUDY / name).read_text(encoding="utf8"))


def check_stale_controls():
    cases = read("pilot.json")["cases"]
    examples = {
        "workshop": (["fee_usd", "12"], ["fee_usd", "15"]),
        "lunch": (["민서", "비빔밥", "2", "일회용"], ["민서", "비빔밥", "1", "일회용"]),
        "volunteers": (["Door", "OPEN", "08:50"], ["Door", "Jo", "08:50"]),
    }
    for case, (current, stale) in examples.items():
        expected = cases[case]["expected"]
        assert current in expected and stale not in expected
        for altered in (False, True):
            rows = [stale if row == current and altered else row for row in expected]
            buffer = io.StringIO(newline="")
            csv.writer(buffer).writerows([rows[0], *reversed(rows[1:])])
            result = assess(buffer.getvalue(), expected, "csv")
            assert result == {"header": True, "rows": not altered}
    print("All three stale controls rejected; reversed current rows accepted.")


def verify_late():
    criteria = read("late-updates.json")["cases"]
    review = read("late-review.json")
    if review.keys() != criteria.keys():
        raise ValueError("The registered and reviewed plans differ")
    totals = {"confirmed": Counter(), "still_open": Counter()}
    for case, updates in criteria.items():
        if review[case].keys() != updates.keys():
            raise ValueError(f"Missing or additional reviewed stage: {case}")
        for stage, registered in updates.items():
            recorded = review[case][stage]
            raw = (STUDY / "runs/pilot" / case / (stage + ".txt")).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == recorded["reply_sha256"]
            reply = raw.decode("utf8")
            assert recorded["evidence"] and all(q and q in reply for q in recorded["evidence"])
            for kind in totals:
                labels = recorded[kind]
                assert len(labels) == len(registered[kind]) and all(label in LABELS for label in labels)
                totals[kind].update(labels)
    for kind, counts in totals.items():
        print(kind, dict(counts))
    return totals


if __name__ == "__main__":
    check_stale_controls()
    verify_late()
