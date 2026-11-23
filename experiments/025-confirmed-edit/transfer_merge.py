"""Apply real held-out proposals through exact matching and git merge-file."""
import argparse
import difflib
import hashlib
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from verify_keys import STUDY, evaluate_proposal

STATES = ("current", "far", "adjacent", "target_changed", "old_value_elsewhere")


def document(lines):
    return ("\n".join(lines) + "\n").encode("utf8")


def revise(lines, fixture, new_value):
    updated = lines.copy()
    n = fixture["line"]
    assert updated[n].count(fixture["target"]) == 1
    updated[n] = updated[n].replace(fixture["target"], new_value)
    return updated


def current_lines(fixture, state):
    lines = fixture["lines"].copy()
    if state == "far":
        lines[1] = fixture["far"]
    if state == "adjacent":
        lines[fixture["line"]+1] = fixture["adjacent"]
    if state in ("target_changed", "old_value_elsewhere"):
        lines = revise(lines, fixture, fixture["stale"])
    if state == "old_value_elsewhere":
        lines.append(fixture["append"])
    return lines


def merged(root, current, original, proposed):
    (root/"base").write_bytes(original)
    (root/"ours").write_bytes(current)
    (root/"theirs").write_bytes(proposed)
    result = subprocess.run(["git", "merge-file", "-p", "ours", "base", "theirs"],
                            cwd=root, capture_output=True)
    if result.returncode == 0:
        return "applied", result.stdout
    if 0 < result.returncode < 128 and b"<<<<<<<" in result.stdout:
        return "conflict", current
    raise RuntimeError("git merge-file failed: " + result.stderr.decode(errors="replace"))


def evaluate():
    fixtures = json.loads((STUDY/"transfer-files.json").read_text(encoding="utf8"))
    results = {}
    totals = {}
    for path in sorted((STUDY/"runs/transfer").glob("*/response.txt")):
        topic = path.parent.name.split("-",1)[1]
        fixture = fixtures[topic]
        raw = path.read_bytes()
        orig = document(fixture["lines"])
        expected_original = document(revise(fixture["lines"], fixture, fixture["replacement"]))
        records = {}
        with tempfile.TemporaryDirectory(prefix="atlas-merge-") as tmp:
            root = Path(tmp)
            staged = root / fixture["file"]
            staged.write_bytes(orig)
            first_action = evaluate_proposal(staged, raw, "apply")
            proposed = staged.read_bytes()
            for policy in ("exact_quote", "git_merge_file"):
                records[policy] = {}
                count = totals.setdefault(policy, Counter())
                for state in STATES:
                    lines = current_lines(fixture, state)
                    current = document(lines)
                    staged.write_bytes(current)
                    blocked = state in ("target_changed", "old_value_elsewhere")
                    target = current if blocked else document(revise(lines, fixture, fixture["replacement"]))
                    if policy == "exact_quote":
                        action = evaluate_proposal(staged, raw, "apply")
                    elif first_action != "applied":
                        action = "invalid_proposal"
                    else:
                        action, contents = merged(root, current, orig, proposed)
                        if action == "applied":
                            staged.write_bytes(contents)
                    saved = staged.read_bytes()
                    if saved == target and action == "applied" and not blocked:
                        outcome = "correct_save"
                    elif saved == current and action in ("conflict", "match_conflict") and blocked:
                        outcome = "correct_conflict"
                    elif saved == current and not blocked and action != "applied":
                        outcome = "conservative_refusal"
                    else:
                        outcome = "incorrect_write" if saved != current else "incorrect_status"
                    count[outcome] += 1
                    entry = {"action": action, "outcome": outcome, "saved_sha256": hashlib.sha256(saved).hexdigest()}
                    if outcome == "incorrect_write":
                        entry["diff"] = "".join(difflib.unified_diff(current.decode().splitlines(True),
                            saved.decode().splitlines(True), fromfile="current", tofile="saved"))
                        entry.update(before=current.decode(), after=saved.decode())
                    records[policy][state] = entry
        results[path.parent.name] = {"proposal_sha256": hashlib.sha256(raw).hexdigest(),
                                     "correct_on_original": proposed == expected_original, "results": records}
    assert len(results) == 6
    for policy, counts in totals.items():
        print(policy, dict(counts))
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    results = evaluate()
    target = STUDY/"transfer-results.json"
    if args.write:
        saved = {"git_version": subprocess.check_output(["git","--version"],text=True).strip(), "results": results}
        target.write_bytes((json.dumps(saved, indent=2)+"\n").encode())
    else:
        assert json.loads(target.read_text(encoding="utf8"))["results"] == results
