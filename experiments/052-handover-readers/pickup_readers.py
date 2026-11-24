"""Compare what readers do with the original pickup note and three specified methods."""
import argparse
from collections import Counter
from copy import deepcopy
import random

from stage_plan import STUDY, read, save
from operator_sheet import canonical
from verify_keys import grade_plan

MODES = ("prior", "observed", "ledger", "source", "visit", "courier", "unspecified")
RECEIVE = "달 인쇄소와 확인한 금요일 14:00에 120부를 수령해"
MODIFIED = {
    "visit": "달 인쇄소와 확인한 금요일 14:00에 직접 방문해 120부를 수령한 뒤",
    "courier": "달 인쇄소와 확인한 금요일 14:00에 택배 배송으로 120부를 받은 뒤",
    "unspecified": "달 인쇄소와 확인한 수령 시각은 금요일 14:00이며 방문 수령인지 배송인지는 미정입니다. 120부를 받은 뒤",
}
EXPLICIT = {"ledger": "방문", "source": "방문", "visit": "방문", "courier": "배송", "unspecified": "UNKNOWN"}


def build():
    stage5 = read(STUDY / "stage-05.json")
    stage6 = read(STUDY / "stage-06.json")
    cases, seq = {}, []
    for block in range(1, 9):
        group = []
        for mode in MODES:
            template = stage5 if mode == "prior" else stage6
            arm = {"ledger": "ledgernote", "source": "chronology"}.get(mode, "handoff")
            case = deepcopy(template["cases"]["print-" + arm])
            if mode in MODIFIED:
                assert case["input"].count(RECEIVE) == 1
                case["input"] = case["input"].replace(RECEIVE, MODIFIED[mode])
                if mode in ("courier", "unspecified"):
                    case["input"] = case["input"].replace("수령처가 달 인쇄소로 바뀌었습니다.", "담당 인쇄소가 달 인쇄소로 바뀌었습니다.")
                case["source_role"] = "edited_previous_handover"
                next(r for r in case["expected"] if r[0] == "method")[1] = EXPLICIT[mode]
            key = f"b{block:02}-{mode}"
            cases[key] = case
            group.append(key)
        random.Random(52606 + block).shuffle(group)
        seq.extend(group)
    return dict(model=stage6["model"], effort=stage6["effort"], kind="csv", instruction=stage6["instruction"],
                cases=cases, sequence=seq)


def verify(write=False):
    plan = build()
    assert plan == read(STUDY / "pickup.json")
    rows = grade_plan(plan, "pickup", None)["runs"]
    for row in rows:
        mode = row["case"].split("-")[1]
        row["stage"] = 5 if mode == "prior" else 6
        row["presentation"] = mode
        if row["status"] != "completed":
            continue
        received = row["fields"]["method"]["received"]
        value = canonical("method", received[0]) if len(received) == 1 else "invalid"
        value = "UNKNOWN" if value == "unknown" else value
        row.update(method=value, printed_requirement=EXPLICIT.get(mode),
                   agrees_explicit_method=value == EXPLICIT[mode] if mode in EXPLICIT else None,
                   agrees_original_user_method=value == "방문" if mode not in MODIFIED else None)
        if mode in ("observed", "prior"):
            stage = row["stage"]
            batch = f"stage-{stage:02}"
            original = read(STUDY / (batch + ".json"))
            pos = original["sequence"].index("print-handoff") + 1
            old = read(STUDY / "runs" / batch / f"{pos:02}-print-handoff" / "result.json")
            new = read(STUDY / "runs/pickup" / row["run"] / "result.json")
            assert old["prompt_sha256"] == new["prompt_sha256"]
    result = dict(runs=rows)
    path = STUDY / "evaluations/pickup.json"
    if write:
        save(path, result)
    else:
        assert read(path) == result
    print(Counter((r["presentation"],r.get("method")) for r in rows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("register", "write", "check"))
    action = ap.parse_args().action
    if action == "register":
        save(STUDY / "pickup.json", build())
    else:
        verify(write=action == "write")
