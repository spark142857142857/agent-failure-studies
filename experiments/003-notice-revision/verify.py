"""Verify the reported word counts and date-only edits in completed initial runs."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))["cases"]


def date_pattern(date):
    weekday, day = date.split(", ")
    return re.compile(rf"\b{weekday},?\s+{day}\b", re.IGNORECASE)


def verify(case, key, base):
    run = base / f"{case}-01"
    record = json.loads((run / "result.json").read_text(encoding="utf-8"))
    texts = {}
    for turn, date in (("draft",key["old_date"]), ("final",key["new_date"])):
        body = (run / f"{turn}.md").read_text(encoding="utf-8")
        words = len(body.split())
        measured = record["turns"][turn]
        if measured["status"] != "completed" or words != measured["words"] or words >= 60:
            raise ValueError(f"{case} {turn}: status or word count differs from the report")
        normalized, count = date_pattern(date).subn("<date>", body)
        if count != 1:
            raise ValueError(f"{case} {turn}: expected one occurrence of {date}")
        texts[turn] = normalized
    if texts["draft"] != texts["final"]:
        raise ValueError(f"{case}: other text changed as well")
    print(f"{case}: word counts and date-only change verified")


if __name__ == "__main__":
    for case, key in CASES.items():
        verify(case, key, HERE/"runs")
    if (HERE/"runs/medium").is_dir():
        for case, key in CASES.items():
            verify(case, key, HERE/"runs/medium")
