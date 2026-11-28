"""Count the numbered desk trials and published station boards from the saved records."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STUDIES = range(1160, 1199)
CITIES = ("bkn", "pdx")
CASES = {
    "calendar instruction": ["weekend-closing-date"],
    "handoff or extraction": ["closed-bike-return", "campground-footnote-length", "soup-only-surcharge"],
    "published source or grading key": ["tax-flow-and-balance", "peer-index-comparator", "correct-average-rejected",
                                       "printed-dash-as-digits", "second-menu-price"],
}


def read(path):
    return json.loads(path.read_bytes())


def station_observations(city):
    directory = HERE / "bike-counter" / "observations" / city
    unique_editions = set()
    errors = {}
    readings = []
    changes_without_new_station_time = 0
    changed_pairs = 0
    compared_pairs = 0
    previous = None
    for pos in range(35):
        path = directory / f"{pos:02}-status.json.gz"
        data = json.loads(gzip.decompress(path.read_bytes()))
        if "error" in data:
            errors[str(pos)] = data["error"]
            previous = None
            continue
        readings.append(data["read_utc"])
        stamp = data["published"]
        unique_editions.add(stamp)
        current = {r["station_id"]: r for r in data["rows"]}
        if previous and previous[0] != stamp:
            before = previous[1]
            for key in before.keys() & current.keys():
                left, right = before[key], current[key]
                compared_pairs += 1
                if left["num_bikes_available"] != right["num_bikes_available"]:
                    changed_pairs += 1
                    if left["last_reported"] is not None and left["last_reported"] == right["last_reported"]:
                        changes_without_new_station_time += 1
        previous = stamp, current
    return {
        "scheduled_reads": 35, "successful_reads": len(readings), "distinct_publication_times": len(unique_editions),
        "errors_by_position": errors, "first_read_utc": readings[0] if readings else None,
        "last_read_utc": readings[-1] if readings else None, "matched_adjacent_station_pairs": compared_pairs,
        "available_bike_count_changed": changed_pairs,
        "count_changed_with_same_station_timestamp": changes_without_new_station_time,
    }


def trial_counts():
    by_study = {}
    totals = Counter()
    usage = Counter()
    for study in sorted(HERE.iterdir()):
        identifier = study.name.split("-")[0]
        if not identifier.isnumeric() or int(identifier) not in STUDIES:
            continue
        counts = Counter()
        for arm in sorted((study / "runs").iterdir()):
            plan = read(study / (arm.name + ".json"))
            expected = {f"{index:02}-{key}" for index, key in enumerate(plan["sequence"], 1)}
            records = sorted(arm.glob("*/result.json"))
            assert expected == {path.parent.name for path in records}, arm
            for path in records:
                record = read(path)
                assert (record["model_requested"], record["effort"]) == ("gpt-6.2-astra", "medium")
                reply = path.with_name("response.txt")
                saved = reply.exists() and reply.stat().st_size > 0
                counts["model_turns"] += 1
                counts["runner_" + record["status"]] += 1
                counts["saved_nonempty_replies"] += int(saved)
                if record["status"] == "interrupted" and saved and record.get("exit_code") == 0:
                    counts["interrupted_with_reply_and_zero_exit"] += 1
                if record.get("usage") is not None:
                    counts["turns_with_usage"] += 1
                    usage.update(record["usage"])
                if 1182 <= int(identifier) <= 1185:
                    counts["requested_native_files"] += 1
                    counts["received_native_files"] += int("delivered_file" in record)
        by_study[study.name] = dict(counts)
        totals.update(counts)
    assert set(STUDIES) == {int(name.split("-")[0]) for name in by_study}
    with (ROOT / "data/observations.jsonl").open(encoding="utf8") as index:
        indexed = Counter(int(json.loads(line)["study"].split("-")[0]) for line in index)
    for study, counts in by_study.items():
        assert counts["model_turns"] == indexed[int(study.split("-")[0])], study
    return {"numbered_studies": len(by_study), "previous_index_rows": sum(v for k,v in indexed.items() if k < STUDIES.start),
            "cumulative_index_rows": sum(v for k,v in indexed.items() if k < STUDIES.stop),
            "totals": dict(totals), "reported_cli_token_fields": dict(usage), "by_study": by_study}


def measure():
    result = trial_counts()
    for slugs in CASES.values():
        for slug in slugs:
            assert all((ROOT / "cases" / slug / name).is_file() for name in ("README.md", "README.ko.md"))
    result["selected_cases_by_origin"] = CASES
    result["stations"] = {city: station_observations(city) for city in CITIES}
    study, = HERE.glob("1196-*")
    readbacks = []
    for name in ("first-arrival", "second-arrival"):
        readbacks.extend(read(study / "evaluations" / (name + ".json"))["runs"])
    result["half_hour_readbacks"] = {
        "recommendations": len(readbacks),
        "correct_current_count": sum(r["submitted_current"] == str(r["source_count"]) for r in readbacks),
        "arrival_status": dict(Counter(r["arrival_status"] for r in readbacks)),
        "changed_dock_count": sum(r["later_count"] is not None and r["source_count"] != r["later_count"] for r in readbacks),
        "later_station_missing": sum(r["later_count"] is None for r in readbacks),
        "later_flagged_open_with_space": sum(r["later_acceptable"] is True for r in readbacks),
        "shortest_seconds_between_answer_and_future_publication": min(r["answer_before_later_publication_seconds"] for r in readbacks),
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = measure()
    path = ROOT / "reports/counter-counts.json"
    if args.write:
        path.write_bytes((json.dumps(result, indent=2) + "\n").encode())
    else:
        assert read(path) == result, path
    print(result["numbered_studies"], "studies,", result["totals"]["model_turns"], "turns,", result["cumulative_index_rows"], "cumulative")
