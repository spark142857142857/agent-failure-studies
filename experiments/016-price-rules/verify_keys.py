"""Validate price keys by accumulating unit/pack charges instead of using a formula."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def cost_at(option,kind,q):
    _,fixed,included,increment=option
    if kind=="subscription":
        cost=fixed
        for used in range(1,q+1):
            if used>included:
                cost+=increment
        return cost
    supplied=0
    cost=fixed
    while supplied<q:
        supplied+=included
        cost+=increment
    return cost


def verify(cards,plan):
    total=0
    for card in cards:
        options=card["options"]
        lo,hi=card["range"]
        expected=[]
        for q in range(lo,hi+1):
            values=[cost_at(o,card["type"],q) for o in options]
            expected.append([o[0] for o,v in zip(options,values) if v==min(values)])
        for case,fixture in plan["cases"].items():
            if case.startswith(card["id"]+"-"):
                assert fixture["expected"]["best"]==expected,case
                total+=len(expected)
    return total


if __name__=="__main__":
    cards=json.loads((HERE/"tariffs.json").read_text())
    plan=json.loads((HERE/"pilot.json").read_text())
    assert verify(cards,plan)==270
    print("All 270 pilot cost and tie checks verified from individual charges")
