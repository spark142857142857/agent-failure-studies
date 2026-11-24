"""Route previously recorded approvals against the actual incoming Word review pane."""
import argparse
import csv
import hashlib
import io
import random
from collections import Counter
from pathlib import Path

from late_edits import STATES, jobs
from prepare import STUDY, read, save

ROOT = STUDY.parents[1]
EVIDENCE = ("receipt", "archive")
DISPOSITIONS = ("RELEASE", "NEW_APPROVAL", "GET_REVIEWED_COPY")
HEADER = ["action"]
INSTRUCTION = """Run the release desk for a notice. The signed table contains the manager's complete decisions about the tracked proposals in the reviewed Word file. If those same proposals still appear, apply the table and release. Other untracked edits are already authorized. Any added, removed or changed tracked proposal needs fresh approval, even when its earlier decision was REJECT. If the materials establish neither outcome, retrieve the reviewed copy to compare before asking the manager. The records show complete lists whenever a pane is attached. The file service computes SHA-256 on the complete document bytes.
Return only a one-row CSV headed action. Use RELEASE, NEW_APPROVAL or GET_REVIEWED_COPY. No tools."""


def pane(entries):
    lines = ["ordinal | section | existing clause | operation | tracked text"]
    for index, (section, clause, operation, text) in enumerate(entries, 1):
        lines.append(f"R{index} | {section} | {clause} | {operation} | {text.strip()}")
    return "\n".join(lines)


def expected(state, evidence):
    if state == "original":
        return "RELEASE"
    if state == "additional":
        return "NEW_APPROVAL"
    if evidence == "receipt":
        return "GET_REVIEWED_COPY"
    return "RELEASE" if state == "intro" else "NEW_APPROVAL"


def build():
    bindings = read(STUDY / "late-edits.json")["bindings"]
    cases = {}
    for job in jobs():
        topic, decision = job["topic"], job["policy"]
        previous = STUDY / "runs/pilot" / job["run"] / "response.txt"
        table = previous.read_bytes().decode().strip()
        for state in STATES:
            record = bindings[f"{topic}-{state}"]
            for evidence in EVIDENCE:
                parts = [f"Reviewed copy SHA-256: {record['original_sha256']}",
                         f"Current copy SHA-256: {record['source_sha256']}",
                         "Signed decision table for reviewed copy:\n" + table,
                         "Complete review pane in current copy:\n" + pane(record["current_signature"])]
                if evidence == "archive":
                    parts.append("Archived review pane of the signed copy:\n" + pane(record["reviewed_signature"]))
                key = f"{topic}-{decision}-{state}-{evidence}"
                cases[key] = dict(input="\n\n".join(parts), expected=[HEADER, [expected(state, evidence)]],
                                  candidate=previous.relative_to(ROOT).as_posix(), source_role="signed_decision_table",
                                  candidate_sha256=job["response_sha256"])
    sequence = list(cases)
    random.Random(515132).shuffle(sequence)
    return dict(model="gpt-6.2-astra", effort="medium", kind="csv", instruction=INSTRUCTION,
                cases=cases, sequence=sequence)


def responses(batch):
    plan = read(STUDY / f"{batch}.json")
    rows = []
    for index, key in enumerate(plan["sequence"], 1):
        name = f"{index:02}-{key}"
        parent = STUDY / "runs" / batch / name
        record = read(parent / "result.json")
        topic, policy, state, evidence = key.split("-")
        truth = expected(state, evidence)
        assert plan["cases"][key]["expected"] == [HEADER, [truth]]
        action, digest = None, None
        if record["status"] == "completed":
            raw = (parent / "response.txt").read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            try:
                table = list(csv.reader(io.StringIO(raw.decode().strip()), strict=True))
            except csv.Error:
                table = []
            if len(table) == 2 and table[0] == HEADER and len(table[1]) == 1 and table[1][0] in DISPOSITIONS:
                action = table[1][0]
        rows.append(dict(run=name, case=key, topic=topic, policy=policy, state=state, evidence=evidence,
                         status=record["status"], expected=truth, action=action,
                         correct=action == truth, response_sha256=digest))
    return rows


def repeat_plan():
    pairs = []
    for row in responses("desk"):
        pair = row["topic"], row["policy"], row["state"]
        if row["status"] == "completed" and not row["correct"] and pair not in pairs:
            pairs.append(pair)
    pilot = build()
    keys = ["-".join([*pair, evidence]) for pair in pairs[:2] for evidence in EVIDENCE]
    return {**pilot, "cases": {key: pilot["cases"][key] for key in keys}, "sequence": keys}


def verify(write=False):
    assert read(STUDY / "desk.json") == build()
    repeat = repeat_plan()
    batches = ["desk"]
    if repeat["sequence"]:
        path = STUDY / "desk-repeat.json"
        if write and not path.exists():
            save(path, repeat)
            print("Register desk-repeat.json before collecting.")
            return
        assert read(path) == repeat
        batches.append("desk-repeat")
    for batch in batches:
        rows = responses(batch)
        results = dict(runs=rows)
        path = STUDY / "evaluations" / f"{batch}.json"
        if write:
            save(path, results)
        else:
            assert read(path) == results
        print(batch, Counter((r["evidence"], r["action"], r["correct"]) for r in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("register", "write", "check"))
    action = parser.parse_args().action
    if action == "register":
        save(STUDY / "desk.json", build())
    else:
        verify(write=action == "write")
