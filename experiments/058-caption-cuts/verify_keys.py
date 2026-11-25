"""Check each expected cue against the millisecond frames that survive editing."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
plan = json.loads((root / "pilot.json").read_text())
for name, case in plan["cases"].items():
    sheet, cuts = case["input"].split("\n\n")
    ranges = [tuple(map(int, line.split(","))) for line in cuts.splitlines()[1:]]
    frames = [i for i in range(10000) if all(i < start or i >= end for start, end in ranges)]
    expected = [["cue","start_ms","end_ms"]]
    for line in sheet.splitlines()[2:]:
        cue, a, b = line.split(",")
        kept = [new for new, old in enumerate(frames) if int(a) <= old < int(b)]
        if kept:
            expected.append([cue,str(kept[0]),str(kept[-1]+1)])
    assert expected == case["expected"], name
print("Eight pilot cue sheets checked against the edited frames.")

