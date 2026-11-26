"""Check each transfer key by actually assigning every panel to a bolt."""
import json
import re
from pathlib import Path

STUDY = Path(__file__).resolve().parent


def find_cut_plan(lengths, bolts):
    if not lengths:
        return [[], []]
    cut, *rest = lengths
    for side in range(2):
        if cut > bolts[side]:
            continue
        available = bolts.copy()
        available[side] -= cut
        tail = find_cut_plan(rest, available)
        if tail is not None:
            tail[side].append(cut)
            return tail
    return None


def first_fit(lengths, bolts):
    available = bolts.copy()
    for cut in sorted(lengths, reverse=True):
        for side in range(2):
            if available[side] >= cut:
                available[side] -= cut
                break
        else:
            return False
    return True


def transfer_keys():
    plan = json.loads((STUDY / "transfer.json").read_text(encoding="utf8"))
    output = {}
    for key, case in plan["cases"].items():
        demand, supply = case["input"].split("Available bolts:")
        lengths = [int(s) for s in re.findall(r"\d+", demand)]
        bolts = [int(s) for s in re.findall(r"\d+", supply)]
        assert len(lengths) == 8 and len(bolts) == 2 and sum(lengths) == sum(bolts)
        assignment = find_cut_plan(lengths, bolts)
        fits = assignment is not None
        assert fits == (case["expected"][1][0] == "YES")
        assert not first_fit(lengths, bolts)
        if assignment is not None:
            assert sorted(assignment[0] + assignment[1]) == sorted(lengths)
            assert list(map(sum, assignment)) == bolts
        output[key] = {"bolts": bolts, "lengths": lengths, "feasible": fits,
                       "one_cut_plan": assignment}
    return output


if __name__ == "__main__":
    expected = json.loads((STUDY / "cut-plans.json").read_text(encoding="utf8"))
    assert expected == transfer_keys()
    print("All 16 transfer keys agree with an independent recursive search.")
