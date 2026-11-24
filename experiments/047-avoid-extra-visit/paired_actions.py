"""Pair the same service and source state in each of the eight repeat blocks."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from prepare import STUDY, read, save
from editorial import audit
from replication_results import TRIPS


def paired():
    annotated = audit()["runs"]
    cells = defaultdict(dict)
    for item in annotated:
        block, topic, state, arm = item["case"].split("-")
        cells[block, topic, state][arm] = item
    details = []
    strata = defaultdict(Counter)
    for (block, topic, state), arms in sorted(cells.items()):
        assert set(arms) == {"source", "travel"}
        for mode in ("code", "quote_reader", "editorial"):
            ordered = [arms[a][mode] for a in ("source", "travel")]
            if any(k in ("INTERRUPTED", "INVALID") for k in ordered):
                transition = "unscorable"
            else:
                if mode == "editorial":
                    visit = {"TRIP", "FINISH"} if state == "missing" else {"TRIP"}
                else:
                    visit = TRIPS if state == "missing" else {"VISIT_FOR_CHECK"}
                flags = tuple(code in visit for code in ordered)
                transition = {(False,False):"neither", (True,True):"both",
                              (True,False):"source_only", (False,True):"travel_only"}[flags]
            strata[topic, state, mode][transition] += 1
            details.append(dict(block=block, topic=topic, state=state, measure=mode,
                                source=ordered[0], travel=ordered[1], visit=transition))
    assert len(cells) == 64
    counts = [dict(topic=topic, state=state, measure=mode, visit=counts)
              for (topic,state,mode),counts in sorted(strata.items())]
    return dict(pairs=details, groups=counts)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = paired()
    target = STUDY / "evaluations/repeat-matched.json"
    if args.write:
        save(target, data)
    else:
        assert read(target) == data
    for r in data["groups"]:
        print(r)
