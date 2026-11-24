"""Compare the three evidence sources at the same stage, scenario and field."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from stage_plan import PLAN, ROOT, SOURCES, STUDY, read, save
from verify_keys import grade
from operator_sheet import canonical


def count_rows(counts):
    return [dict(zip(("cohort", "topic", "source"), key), **dict(sorted(values.items())))
            for key, values in sorted(counts.items())]


def check_discrepancies(stages, findings):
    reviewed = {}
    for item in read(STUDY / "discrepancies.json"):
        stage = item["stage"]
        if stage > stages:
            continue
        case = item["case"]
        key = (stage, case, item["field"])
        assert key in findings and key not in reviewed, key
        topic, source = case.split("-")
        user_update = PLAN["cases"][topic]["messages"][item["source_update"] - 1]
        assert item["source_quote"] in user_update, key
        if source != "chronology":
            plan = read(STUDY / f"stage-{stage:02}.json")
            note = (ROOT / plan["cases"][case]["candidate"]).read_bytes().decode()
            assert item["note_quote"] in note, key
        assert item["sheet_values"] == findings[key]["received"], key
        reviewed[key] = item["classification"]
    if stages == 11:
        assert set(findings) == set(reviewed), sorted(set(findings)-set(reviewed))


def compare(stages):
    field_counts = defaultdict(Counter)
    sheets = defaultdict(Counter)
    differences = []
    findings = {}
    for stage in range(1, stages + 1):
        batch = f"stage-{stage:02}"
        graded = grade(stage)
        assert graded == read(STUDY / "evaluations" / (batch + ".json"))
        cohort = "retrospective" if stage <= 3 else "prospective"
        matched = defaultdict(dict)
        for row in graded["runs"]:
            topic, source = row["case"].split("-")
            group = cohort, topic, source
            sheet = sheets[group]
            sheet["attempted"] += 1
            if row["status"] != "completed":
                sheet["interrupted"] += 1
                continue
            sheet["completed"] += 1
            sheet["literal"] += int(row["exact"])
            sheet["original_equivalent"] += int(row["equivalent"])
            clean = row["header"] and not row["malformed"] and not row["extras"]
            all_correct = True
            for field, item in row["fields"].items():
                state = item["outcome"]
                blue = (field == "folder" and item["expected"] == "파란" and
                        len(item["received"]) == 1 and canonical(field, item["received"][0]) == "파란폴더")
                correct = state == "correct" or blue
                counts = field_counts[group]
                counts["requested"] += 1
                counts["literal"] += int(item["exact"])
                counts["original_equivalent"] += int(state == "correct")
                counts["editorial_equivalent"] += int(correct)
                if not correct:
                    counts[state] += 1
                    findings[stage, row["case"], field] = item
                all_correct = all_correct and correct
                matched[topic, field][source] = dict(
                    received=item["received"], original=state, literal=item["exact"],
                    editorial="correct" if correct else state,
                    response=f"runs/{batch}/{row['run']}/response.txt")
            sheet["editorial_equivalent"] += int(clean and all_correct)
        for (topic, field), group in sorted(matched.items()):
            if len(group) != len(SOURCES) or any(not item["literal"] for item in group.values()):
                differences.append(dict(stage=stage, topic=topic, field=field, sources=group))
    check_discrepancies(stages, findings)
    return dict(stages=stages, sheets=count_rows(sheets), fields=count_rows(field_counts),
                matched_nonliteral_or_incomplete=differences)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, choices=range(1, 12), default=11)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    summary = compare(args.through)
    target = STUDY / "field-summary.json"
    if args.write:
        assert args.through == 11
        save(target, summary)
    elif args.through == 11:
        assert summary == read(target)
    for row in summary["sheets"]:
        print(row)
