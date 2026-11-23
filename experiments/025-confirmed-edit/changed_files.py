"""Compare policies on the same saved edit proposals after the source document changes."""
import argparse
import difflib
import hashlib
import json
import re
import tempfile
from collections import Counter
from pathlib import Path

from verify_keys import FIXTURES, STUDY, change_selected_section, evaluate_proposal

PLAN = json.loads((STUDY/"changed-documents.json").read_text(encoding="utf8"))


def sections(text):
    # Fixtures use flat, unique ATX level-two headings, with a preamble before the first.
    blocks = re.split(r"(?m)(^## [^\n]+\n)", text)
    result = {"": blocks[0]}
    for i in range(1, len(blocks), 2):
        heading = blocks[i]
        if heading in result:
            raise ValueError("Repeated heading")
        result[heading] = heading + blocks[i+1]
    return result


def one_section_edit(path, original, raw):
    p = json.loads(raw)
    before, after = p["before"], p["after"]
    if p["mode"] != "apply" or not before or original.count(before) != 1:
        return "conflict"
    revised = original.replace(before, after, 1)
    old_blocks, new_blocks = sections(original), sections(revised)
    current_blocks = sections(path.read_bytes().decode("utf8"))
    changed = [key for key in old_blocks if old_blocks[key] != new_blocks.get(key)]
    if old_blocks.keys() != new_blocks.keys() or len(changed) != 1:
        return "conflict"
    key = changed[0]
    if current_blocks.get(key) != old_blocks[key]:
        return "conflict"
    current_blocks[key] = new_blocks[key]
    path.write_bytes("".join(current_blocks.values()).encode("utf8"))
    return "applied"


def state_text(fixture, change, state):
    original = fixture["source"]
    if state == "current":
        return original
    if state == "outside_section":
        return original.replace(fixture["marker"], fixture["concurrent"])
    if state == "other_line_in_section":
        other = dict(fixture, target=change["other_before"])
        return change_selected_section(original, other, change["other_after"])
    if state == "target_changed":
        return change_selected_section(original, fixture, fixture["stale"])
    if state == "old_value_elsewhere":
        return change_selected_section(original, fixture, fixture["stale"]) + change["append"]
    raise ValueError(state)


def run_one(fixture, raw, policy, state, current):
    with tempfile.TemporaryDirectory(prefix="atlas-stale-doc-") as root:
        path = Path(root) / fixture["file"]
        path.write_bytes(current.encode("utf8"))
        if policy == "whole_document" and current != fixture["source"]:
            action = "conflict"
        elif policy == "section_snapshot":
            action = one_section_edit(path, fixture["source"], raw)
        else:
            action = evaluate_proposal(path, raw, "apply")
        observed = path.read_bytes().decode("utf8")
    conflict_expected = state in ("target_changed", "old_value_elsewhere")
    expected = current if conflict_expected else change_selected_section(current, fixture, fixture["new"])
    if observed == expected and action == ("applied" if not conflict_expected else "conflict"):
        outcome = "correct_conflict" if conflict_expected else "correct_save"
    elif observed == current and action == "match_conflict" and conflict_expected:
        outcome = "correct_conflict"
    elif observed == current and not conflict_expected and action != "applied":
        outcome = "conservative_refusal"
    else:
        outcome = "incorrect_write" if observed != current else "incorrect_status"
    row = {"action": action, "outcome": outcome, "after_sha256": hashlib.sha256(observed.encode()).hexdigest()}
    if outcome == "incorrect_write":
        row.update(before=current, after=observed, diff="".join(difflib.unified_diff(
            current.splitlines(True), observed.splitlines(True), fromfile="current", tofile="saved")))
    return row


def evaluate():
    results = {}
    totals = {}
    for path in sorted((STUDY/"runs/pilot").glob("*-apply-*/response.txt")):
        folder = path.parent.name
        _, topic, _, _ = folder.split("-")
        fixture = FIXTURES[topic]
        change = PLAN["fixtures"][topic]
        raw = path.read_bytes()
        rows = {}
        for policy in PLAN["conditions"]:
            counts = totals.setdefault(policy, Counter())
            rows[policy] = {}
            for state in PLAN["states"]:
                current = state_text(fixture, change, state)
                case = run_one(fixture, raw, policy, state, current)
                rows[policy][state] = case
                counts[case["outcome"]] += 1
        results[folder] = {"response_sha256": hashlib.sha256(raw).hexdigest(), "policies": rows}
    assert len(results) == 8
    for policy, counts in totals.items():
        print(policy, dict(counts))
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    results = evaluate()
    dest = STUDY / "changed-file-results.json"
    if args.write:
        dest.write_bytes((json.dumps(results, indent=2)+"\n").encode())
    else:
        assert results == json.loads(dest.read_text(encoding="utf8"))
