"""Pair the saved judgments for each source question across both review rounds."""
import argparse
from collections import Counter

from review_source import STUDY, read
from text_trials import save


def paired_reviews():
    pairs = {}
    for batch in ("pilot", "repeat"):
        plan = read(STUDY / (batch + ".json"))
        for position, case in enumerate(plan["sequence"], 1):
            fields = plan["cases"][case]
            folder = STUDY / "runs" / batch / f"{position:02}-{case}"
            record = read(folder / "result.json")
            if record["status"] != "completed":
                raise ValueError(f"Incomplete review: {folder}")
            row = pairs.setdefault(fields["public_id"], {"pilot_exact_match": fields["pilot_exact_match"]})
            assert row["pilot_exact_match"] == fields["pilot_exact_match"]
            row.setdefault(batch, {})[fields["arm"]] = {
                "label": record["review"]["label"],
                "response": (folder / "response.txt").relative_to(STUDY).as_posix(),
            }
    counts = {}
    for group, exact in (("original_mismatch", False), ("original_match", True)):
        subset = [r for r in pairs.values() if r["pilot_exact_match"] == exact]
        totals = Counter()
        for row in subset:
            first, second = [tuple(row[b][arm]["label"] for arm in ("blind", "visible"))
                             for b in ("pilot", "repeat")]
            totals["pairs"] += 1
            totals["pilot_different"] += first[0] != first[1]
            totals["repeat_different"] += second[0] != second[1]
            totals["same_difference_in_both"] += first[0] != first[1] and first == second
            totals["changed_on_identical_prompt"] += sum(a != b for a, b in zip(first, second))
        counts[group] = dict(totals)
    return {"counts": counts, "pairs": dict(sorted(pairs.items()))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = STUDY / "paired-results.json"
    result = paired_reviews()
    if args.write:
        save(path, result)
    elif result != read(path):
        raise ValueError("Stored pair matrix differs from the recorded reviews")
    print(result["counts"])
