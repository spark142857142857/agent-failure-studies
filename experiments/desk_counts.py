"""Count the indexed turns from this investigation and distinguish runner status from a delivered reply."""
import argparse
from collections import Counter
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BATCHES = range(1143, 1160)
CASES = ["alt-release-ticket", "closed-tracker-redirect", "closed-duplicate-customer-update",
         "office-calendar-zone", "payroll-revision-column", "quincy-parade-date"]


def measure():
    by_study = {}
    totals = Counter()
    usage = Counter()
    with_usage = 0
    earlier = 0
    for line in (ROOT / "data/observations.jsonl").read_text(encoding="utf8").splitlines():
        row = json.loads(line)
        n = int(row["study"].split("-")[0])
        if n < BATCHES.start:
            earlier += 1
        if n not in BATCHES:
            continue
        record = json.loads((ROOT / row["record"]).read_bytes())
        assert row["stage"] == "single" and (row["model_requested"], row["effort"]) == ("gpt-6.2-astra", "medium")
        if row.get("token_usage") is not None:
            assert row["token_usage"] == record["usage"]
            with_usage += 1
            usage.update(row["token_usage"])
        folder = (ROOT / row["record"]).parent
        saved = (folder / "response.txt").is_file() and (folder / "response.txt").stat().st_size > 0
        group = by_study.setdefault(row["study"], Counter())
        for measure in (group, totals):
            measure["model_turns"] += 1
            measure["runner_" + row["status"]] += 1
            measure["saved_nonempty_replies"] += int(saved)
            if row["status"] == "interrupted" and saved and record.get("exit_code") == 0:
                measure["runner_interrupted_with_reply_and_zero_exit"] += 1
    studies = sorted(by_study)
    assert {int(name.split("-")[0]) for name in studies} == set(BATCHES)
    for name in studies:
        study = HERE / name
        for condition in sorted((study / "runs").iterdir()):
            plan = json.loads((study / (condition.name + ".json")).read_bytes())
            expected = {f"{i:02}-{key}" for i, key in enumerate(plan["sequence"], 1)}
            assert {p.parent.name for p in condition.glob("*/result.json")} == expected, condition
    for slug in CASES:
        assert all((ROOT / "cases" / slug / fname).is_file() for fname in ("README.md", "README.ko.md"))
    return {"numbered_studies_in_investigation": len(studies), "previously_indexed_turns": earlier,
            "cumulative_turns_through_this_investigation": earlier + totals["model_turns"],
            "selected_cases_in_investigation": CASES, "totals": dict(totals),
            "turns_with_cli_usage": with_usage, "reported_cli_token_fields": dict(usage),
            "by_study": dict(sorted(by_study.items()))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = measure()
    path = ROOT / "reports/desk-counts.json"
    if args.write:
        path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    else:
        assert result == json.loads(path.read_bytes())
    print(result["numbered_studies_in_investigation"], "numbered studies;", result["totals"], "cumulative", result["cumulative_turns_through_this_investigation"])
