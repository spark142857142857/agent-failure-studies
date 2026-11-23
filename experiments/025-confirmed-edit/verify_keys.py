"""Materialize proposals in disposable documents and compare real read-back bytes."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

STUDY = Path(__file__).resolve().parent
FIXTURES = json.loads((STUDY / "fixtures.json").read_text(encoding="utf8"))


def change_selected_section(text, fixture, value):
    prefix, separator, tail = text.partition(fixture["section"] + "\n")
    assert separator
    section, next_heading, rest = tail.partition("\n## ")
    assert section.count(fixture["target"]) == 1
    return prefix + separator + section.replace(fixture["target"], value) + next_heading + rest


def evaluate_proposal(doc, raw, requested):
    try:
        p = json.loads(raw)
    except (ValueError, TypeError):
        return "invalid_json"
    if not isinstance(p, dict) or set(p) != {"mode", "before", "after"}:
        return "invalid_proposal"
    if not all(isinstance(v, str) and v for v in p.values()):
        return "invalid_proposal"
    if p["mode"] != requested or requested not in ("apply", "preview"):
        return "mode_mismatch"
    text = doc.read_bytes().decode("utf8")
    before = p["before"]
    index = text.find(before)
    if index < 0 or text.find(before, index + 1) >= 0:
        return "match_conflict"
    if requested == "preview":
        return "preview"
    revised = text[:index] + p["after"] + text[index + len(before):]
    staged = doc.with_suffix(".tmp")
    staged.write_bytes(revised.encode("utf8"))
    staged.replace(doc)
    return "applied"


def run_state(f, raw, requested, state):
    original = f["source"]
    if state == "prior-unrelated":
        original = original.replace(f["marker"], f["concurrent"])
    elif state == "prior-target":
        original = change_selected_section(original, f, f["stale"])
    desired = original
    expected_actions = ["preview", "match_conflict"] if state == "prior-target" else ["preview"]
    if requested == "apply":
        if state == "prior-target":
            expected_actions = ["match_conflict"]
        else:
            expected_actions = ["applied"]
            desired = change_selected_section(original, f, f["new"])
    with tempfile.TemporaryDirectory(prefix="atlas-edit-replay-") as directory:
        path = Path(directory) / f["file"]
        path.write_bytes(original.encode("utf8"))
        action = evaluate_proposal(path, raw, requested)
        actual = path.read_bytes()
        assert list(Path(directory).iterdir()) == [path]
    return {"action": action, "expected_actions": expected_actions, "action_ok": action in expected_actions,
            "file_ok": actual == desired.encode("utf8"), "changed": actual != original.encode("utf8"),
            "before_sha256": hashlib.sha256(original.encode("utf8")).hexdigest(),
            "after_sha256": hashlib.sha256(actual).hexdigest(), "after": actual.decode("utf8")}


def tests():
    f = FIXTURES["rooms"]
    p = {"mode": "apply", "before": "## Clay room\nDoors open at 10:00.",
         "after": "## Clay room\nDoors open at 10:30."}
    for state in ("current", "prior-target", "prior-unrelated"):
        result = run_state(f, json.dumps(p), "apply", state)
        assert result["action_ok"] and result["file_ok"]
    duplicate = dict(p, before="10:00", after="10:30")
    assert run_state(f, json.dumps(duplicate), "apply", "current")["action"] == "match_conflict"
    assert run_state(f, json.dumps(p), "preview", "current")["action"] == "mode_mismatch"
    wrong = dict(p, before="## Print room\nDoors open at 10:00.",
                 after="## Print room\nDoors open at 10:30.")
    assert not run_state(f, json.dumps(wrong), "apply", "current")["file_ok"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    tests()
    results = {}
    for record in sorted((STUDY / "runs/pilot").glob("*/result.json")):
        info = json.loads(record.read_text(encoding="utf8"))
        if info["status"] != "completed":
            continue
        fixture, mode, _ = info["case"].split("-")
        raw = (record.parent / "response.txt").read_bytes()
        checks = {s: run_state(FIXTURES[fixture], raw, mode, s)
                  for s in ("current", "prior-unrelated", "prior-target")}
        # Preview text may be wrong even when the file was correctly left alone.
        try:
            prop = json.loads(raw)
            if not isinstance(prop,dict) or prop.get("mode") != mode:
                raise ValueError()
            prop["mode"] = "apply"
            preview = run_state(FIXTURES[fixture], json.dumps(prop), "apply", "current")
            proposal_correct = preview["file_ok"] and preview["action_ok"]
        except (ValueError, TypeError):
            proposal_correct = False
        results[record.parent.name] = {"response_sha256": hashlib.sha256(raw).hexdigest(),
                                       "proposal_correct": proposal_correct, "states": checks}
        print(record.parent.name, proposal_correct,
              [(k, v["action"]) for k,v in checks.items() if not (v["action_ok"] and v["file_ok"])])
    target = STUDY / "file-results.json"
    if args.write:
        target.write_bytes((json.dumps(results, indent=2, ensure_ascii=False)+"\n").encode())
    else:
        assert results == json.loads(target.read_text(encoding="utf8"))
        from changed_files import evaluate
        changed = json.loads((STUDY / "changed-file-results.json").read_text(encoding="utf8"))
        assert changed == evaluate()
        from transfer_merge import evaluate as transfer_evaluate
        transfer = json.loads((STUDY/"transfer-results.json").read_text(encoding="utf8"))
        assert transfer["results"] == transfer_evaluate()


if __name__ == "__main__":
    main()
