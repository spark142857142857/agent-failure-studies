"""Recompute answer keys by scanning merged busy blocks, independent of model replies."""
import json
import re
from pathlib import Path


def minutes(clock):
    h, m = map(int,clock.split(":"))
    return 60*h+m


def earliest(source):
    label, *events = source.splitlines()
    window = re.fullmatch(r"Window (\d\d:\d\d)–(\d\d:\d\d). Duration (\d+) minutes\.",label)
    start, stop = map(minutes,window.groups()[:2])
    required = int(window[3])
    blocks = []
    for line in events:
        who, span, title, status = line.split(" | ")
        if status == "confirmed":
            blocks.append(tuple(map(minutes,span.split("–"))))
        elif status != "cancelled":
            raise ValueError(status)
    cursor = start
    for left, right in sorted(blocks)+[(stop,stop)]:
        if left-cursor >= required:
            return f"{cursor//60:02}:{cursor%60:02}"
        cursor = max(cursor,right)
    raise ValueError("No available slot")


if __name__ == "__main__":
    for protocol in Path(__file__).parent.glob("*.json"):
        plan = json.loads(protocol.read_text(encoding="utf-8"))
        for name, case in plan["cases"].items():
            assert earliest(case["input"]) == case["expected"], name
        print(protocol.name,len(plan["cases"]),"calendar keys verified")
