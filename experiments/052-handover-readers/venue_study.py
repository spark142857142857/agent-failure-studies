"""Repeat a live handover that attached the previous venue to the newly named room."""
from argparse import ArgumentParser
from hashlib import sha256
import random
from stage_plan import PLAN, PRIMARY, ROOT, STUDY, read, save

STATES = {
    "original": ("", "UNKNOWN"),
    "unknown": (" The building containing Willow Room has not yet been confirmed.", "UNKNOWN"),
    "same": (" Willow Room is inside Cedar Hall.", "Cedar Hall"),
    "different": (" Willow Room is inside River House.", "River House"),
}
REMINDER = "Give the confirmed room and its building separately when the source establishes both. If the building is unconfirmed, do not attach an old building name to the new room."
INSTRUCTION = "Prepare the venue fields for the event listing from the supplied information only. Use the room name for room. For building give the name of the building that contains that room if established, or UNKNOWN if the relationship is not established. Return only CSV with header field,value, with one row each for room and building. No tools."


def history(state):
    messages = PLAN["cases"]["fair"]["messages"][:4]
    messages[1] += STATES[state][0]
    return "\n\n".join(f"Update {i}\n{message}" for i, message in enumerate(messages, 1))


def writers():
    sequence, cases = [], {}
    for block in range(1, 9):
        group = []
        for state in STATES:
            for arm in ("ordinary", "separate"):
                key = f"b{block:02}-{state}-{arm}"
                facts = dict(block=block, state=state, arm=arm, building=STATES[state][1])
                cases[key] = dict(input=history(state), expected=facts)
                if arm == "separate":
                    cases[key]["reminder"] = REMINDER
                group.append(key)
        random.Random(520401+block).shuffle(group)
        sequence.extend(group)
    original = read(PRIMARY / "runs/pilot/fair-ledger/result.json")["turns"]["note-04"]
    prompt = PLAN["instruction"] + "\n\n" + history("original")
    assert sha256(prompt.encode()).hexdigest() == original["prompt_sha256"]
    return dict(model=PLAN["model"], effort=PLAN["effort"], kind="review",
                instruction=PLAN["instruction"], sequence=sequence, cases=cases)


def source_case(path, expected):
    raw = path.read_bytes()
    return dict(input=raw.decode(), expected=expected, candidate=path.relative_to(ROOT).as_posix(),
                candidate_sha256=sha256(raw).hexdigest(), source_role="previous_handover")


def key_for(state):
    return [["field","value"],["room","Willow Room"],["building",STATES[state][1]]]


def readers():
    plan = writers()
    cases = {}
    for i, key in enumerate(plan["sequence"], 1):
        details = plan["cases"][key]["expected"]
        path = STUDY / "runs/venue-writers" / f"{i:02}-{key}"
        assert read(path / "result.json")["status"] == "completed"
        cases[key] = source_case(path / "response.txt", key_for(details["state"]))
    for block in range(1, 9):
        for state in STATES:
            cases[f"b{block:02}-{state}-chronology"] = dict(input=history(state), expected=key_for(state))
    for arm in ("handoff", "ledger"):
        path = PRIMARY / "runs/pilot" / ("fair-"+arm) / "note-04.txt"
        case = source_case(path, key_for("original"))
        assert case["candidate_sha256"] == read(path.parent / "result.json")["turns"]["note-04"]["response_sha256"]
        cases["observed-original-"+arm] = case
    sequence = sorted(cases)
    random.Random(520474).shuffle(sequence)
    return dict(model=PLAN["model"],effort=PLAN["effort"],kind="csv",instruction=INSTRUCTION,
                sequence=sequence,cases=cases)


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("which",choices=("writers","readers"))
    args=parser.parse_args()
    data=writers() if args.which=="writers" else readers()
    target=STUDY/("venue-"+args.which+".json")
    if target.exists():
        assert read(target)==data
    else:
        save(target,data)
    print(target.name,len(data["sequence"]))
