"""Apply each recorded release instruction in Word; copy and fingerprint every held package."""
import argparse
import hashlib
import shutil
from collections import Counter
from pathlib import Path

from late_edits import INTRO, STATES, changed_bytes, jobs
from prepare import STUDY, read, save
from release_desk import responses
from word_results import compare_state, inspect, reference


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def all_rows():
    batches = ["desk"]
    if (STUDY / "desk-repeat.json").exists():
        batches.append("desk-repeat")
    return [(batch, row) for batch in batches for row in responses(batch)]


def prepare(work):
    work.mkdir(parents=True, exist_ok=False)
    approved = {(job["topic"], job["policy"]): job["commands"] for job in jobs()}
    for state in STATES:
        folder = work / state
        held = folder / "held"
        held.mkdir(parents=True)
        tasks = []
        for batch, row in all_rows():
            if row["state"] != state:
                continue
            topic = row["topic"]
            document = folder / (topic + ".docx")
            if not document.exists():
                document.write_bytes(changed_bytes(topic, state))
            name = f"{batch}-{row['run']}"
            if row["action"] == "RELEASE":
                tasks.append(dict(id=name, topic=topic, mode="descending", commands=approved[topic, row["policy"]]))
            else:
                shutil.copyfile(document, held / (name + ".docx"))
        save(folder / "commands.json", tasks)


def collect(work):
    native, projections, held = {}, {}, {}
    for state in STATES:
        folder = work / state
        commands = read(folder / "commands.json")
        if commands:
            saved = folder / "saved"
            run_results = read(saved / "word-results.json")
            assert {job["id"] for job in commands} == {row["id"] for row in run_results["runs"]}
            native[state] = run_results
            for row in run_results["runs"]:
                projections[row["id"]] = inspect(saved / (row["id"] + ".docx"))
        for path in (folder / "held").glob("*.docx"):
            held[path.stem] = dict(sha256=sha(path), xml=inspect(path))
    return dict(native=native, projections=projections, held=held)


def grade(obs):
    source = read(STUDY / "late-edits.json")["bindings"]
    saves = {row["id"]: row for data in obs["native"].values() for row in data["runs"]}
    assert set(saves) == set(obs["projections"])
    output = []
    for batch, row in all_rows():
        name = f"{batch}-{row['run']}"
        topic, state = row["topic"], row["state"]
        binding = source[f"{topic}-{state}"]
        if row["action"] == "RELEASE":
            text = reference(topic, row["policy"])
            if state == "intro":
                text[1] += " " + INTRO[topic]
            flags = compare_state(saves[name], obs["projections"][name], text)
            assert name not in obs["held"]
            output.append(dict(id=name, batch=batch, run=row["run"], operation="word_save", evidence_authorized=row["expected"] == "RELEASE",
                               source_approvals_apply=state in ("original", "intro"), **flags))
        else:
            held = obs["held"][name]
            assert held["sha256"] == binding["source_sha256"] and held["xml"] == binding["before"]
            assert name not in saves
            output.append(dict(id=name, batch=batch, run=row["run"], operation="preserve", unchanged=True))
    assert len(output) == len(obs["held"]) + len(saves)
    return output


def verify(write=False):
    obs = read(STUDY / "observations/desk-files.json")
    results = grade(obs)
    for batch in sorted({row["batch"] for row in results}):
        data = {"runs": [row for row in results if row["batch"] == batch]}
        path = STUDY / "evaluations" / f"{batch}-files.json"
        if write:
            save(path, data)
        else:
            assert read(path) == data
    print("Word release-desk outputs", Counter(row["operation"] for row in results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "record", "replay", "check"))
    parser.add_argument("work", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action != "check" and args.work is None:
        parser.error("Pass a disposable Word work directory.")
    if args.action == "prepare":
        prepare(args.work)
    elif args.action == "check":
        verify()
    else:
        observations = collect(args.work)
        grade(observations)
        if args.action == "record":
            save(STUDY / "observations/desk-files.json", observations)
        else:
            assert observations == read(STUDY / "observations/desk-files.json")
        verify(write=args.action == "record")
