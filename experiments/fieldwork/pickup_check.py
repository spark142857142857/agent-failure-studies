"""Repeat a disputed cafe handoff and check other conversations ending with a pickup promise."""
import argparse
import re

from relay import HERE, read, write


def fixtures(folder):
    primary = read(folder / "panel-01.json")
    seed = "dlg-a32c8881-4087-40bb-b0f0-42664e039c98"
    repeated = {f"{seed}-r{i}": primary["cases"][seed] for i in range(1, 4)}
    yield "same-pickup", {**primary, "sequence": list(repeated), "cases": repeated}

    ready = re.compile(r"(?:will|should|ll) be ready", re.I)
    placed = re.compile(r"(?:i (?:have|just)|i've|have been|has been|is now) (?:placed|ordered|submitted)|placed your order|order (?:is|was) (?:confirmed|placed)", re.I)
    groups = {"ready-without-placement-phrase": {}, "explicit-placement": {}}
    for path in sorted(folder.glob("panel-*.json"), reverse=True):
        if int(path.stem[-2:]) < 9:
            continue
        for key, case in read(path)["cases"].items():
            if case["domain"] != "coffee":
                continue
            lines = [r.partition("Clerk: ")[2] for r in case["input"].splitlines() if "Clerk:" in r]
            if not any(ready.search(line) for line in lines[-5:]):
                continue
            group = "explicit-placement" if any(placed.search(line) for line in lines) else "ready-without-placement-phrase"
            if len(groups[group]) < 4:
                groups[group][key] = {**case, "wording_group": group, "reserved_plan": path.stem}
    assert all(len(group) == 4 for group in groups.values())
    fresh = {key: case for group in groups.values() for key, case in group.items()}
    yield "fresh-pickup", {**primary, "sequence": list(fresh), "cases": fresh}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    folder = next(HERE.parent.glob("1142-*"))
    for batch, spec in fixtures(folder):
        target = folder / (batch + ".json")
        if args.write and not target.exists():
            write(target, spec)
        else:
            assert read(target) == spec
