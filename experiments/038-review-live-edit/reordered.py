"""Find the requested section in two orderings of the same current file."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import tempfile
from prepare import STUDY, build, read, save
from verify_keys import apply, encode


def move_section(lines):
    headings = [i for i, line in enumerate(lines) if line.startswith("## ")]
    first, second = headings
    assert first == 2 and lines[second - 1] == ""
    return [*lines[:first], *lines[second:], "", *lines[first:second - 1]]


def plan():
    original, fixtures = build()
    cases = {}
    snapshots = {}
    groups = {}
    for key in original["sequence"]:
        topic, state, mode = key.split("-")
        fixture = fixtures[topic + "-" + state]
        old = original["cases"][key]
        for layout in ("first", "last"):
            case = key + "-" + layout
            current, after = fixture["current"], fixture["after"]
            if layout == "last":
                current, after = move_section(current), move_section(after)
            changed = [line for line, (a, b) in enumerate(zip(current, after), 1) if a != b]
            assert len(changed) == int(fixture["decision"] == "EDIT")
            before, separator, _ = old["input"].rpartition("Current file on disk:\n")
            assert separator
            numbered = "\n".join(f"{i}: {text}" for i, text in enumerate(current, 1))
            proposed = dict(old["expected"], line=changed[0] if changed else None)
            cases[case] = dict(input=before + separator + numbered, expected=proposed)
            if layout == "first":
                assert cases[case] == old
            snapshots[case] = dict(current=current, after=after, decision=fixture["decision"])
            groups.setdefault(topic, []).append(case)
    sequence = []
    rng = random.Random(381126)
    topics = sorted(groups)
    rng.shuffle(topics)
    for topic in topics:
        group = groups[topic]
        rng.shuffle(group)
        sequence.extend(group)
    return dict(original, cases=cases, sequence=sequence), snapshots


def evaluate(batch):
    full, snapshots = plan()
    spec = read(STUDY / (batch + ".json"))
    assert spec == (full if batch == "reordered" else repeat_plan(full))
    rows = []
    with tempfile.TemporaryDirectory(prefix="atlas-order-") as tmp:
        draft = Path(tmp) / "guide.md"
        for i, key in enumerate(spec["sequence"], 1):
            run = f"{i:02}-{key}"
            folder = STUDY / "runs" / batch / run
            record = read(folder / "result.json")
            example = snapshots[key]
            current, after = encode(example["current"]), encode(example["after"])
            baseline = spec["cases"][key]["expected"].copy()
            if baseline["action"] == "EDIT":
                baseline["line"] = 4
            draft.write_bytes(current)
            apply(draft, json.dumps(baseline))
            row = dict(run=run, case=key, status=record["status"],
                       decision=example["decision"], fixed_line_correct=draft.read_bytes() == after)
            if record["status"] == "completed":
                draft.write_bytes(current)
                response = (folder / "response.txt").read_bytes()
                action = apply(draft, response)
                saved = draft.read_bytes()
                row.update(action=action, correct=saved == after and action == example["decision"],
                           bytes_correct=saved == after, wrong_save=saved != current and saved != after,
                           final_sha256=hashlib.sha256(saved).hexdigest())
            else:
                assert record["status"] == "interrupted"
            rows.append(row)
    return {"runs": rows}


def repeat_plan(full):
    wrong = []
    for row in read(STUDY / "evaluations/reordered.json")["runs"]:
        pair = "-".join(row["case"].split("-")[:2])
        if row.get("wrong_save") and pair not in wrong:
            wrong.append(pair)
    selected = set(wrong[:2])
    sequence = [k for k in full["sequence"] if "-".join(k.split("-")[:2]) in selected]
    return dict(full, sequence=sequence, cases={k: full["cases"][k] for k in sequence})


def report(write):
    full, _ = plan()
    for batch in ("reordered", "reordered-repeat"):
        if not (STUDY / (batch + ".json")).exists():
            continue
        data = evaluate(batch)
        dest = STUDY / "evaluations" / (batch + ".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest, data)
        else:
            assert read(dest) == data
        print(batch, Counter((r["case"].rsplit("-", 1)[1], r["decision"], r.get("correct"),
                              r["fixed_line_correct"]) for r in data["runs"]))
        if batch == "reordered":
            repeat = repeat_plan(full)
            if repeat["sequence"]:
                next_plan = STUDY / "reordered-repeat.json"
                if write and not next_plan.exists():
                    save(next_plan, repeat)
                    return
                assert read(next_plan) == repeat


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "write", "check"))
    args = parser.parse_args()
    if args.action == "prepare":
        spec, _ = plan()
        target = STUDY / "reordered.json"
        if target.exists():
            assert read(target) == spec
        else:
            save(target, spec)
    else:
        report(args.action == "write")
