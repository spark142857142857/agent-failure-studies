"""Count paired whole receipts against the publisher and the editorial reading of the crop."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from adjudicate import compare
from source import STUDY, read, save
from verify_keys import score


def summarize(batch, partial=False):
    primary = score(batch, partial)["runs"]
    by_run = {r["run"]: r for r in compare(batch, partial)["runs"]}
    receipts = defaultdict(dict)
    field_counts = defaultdict(Counter)
    for row in primary:
        key, mode = row["case"].split("-")
        if row["status"] != "completed":
            receipts[key][mode] = {"status": row["status"]}
            continue
        editorial = by_run[row["run"]]["fields"]
        assessable = all(f["printed_match"] is not None for f in editorial.values())
        structure = row["header"] and not row["extra"]
        clean_printed = (structure and all(f["printed_match"] for f in editorial.values())
                         if assessable else None)
        receipts[key][mode] = dict(status="completed", literal=row["exact"],
                                   numeric=row["numeric"], printed=clean_printed)
        for name, field in editorial.items():
            field_counts[mode, name][field["comparison"]] += 1
    pairs = defaultdict(Counter)
    for key, modes in receipts.items():
        for criterion in ("literal", "numeric", "printed"):
            if any(modes.get(mode, {}).get("status") != "completed" for mode in ("scan", "transcript")):
                outcome = "incomplete_pair"
            else:
                scan = modes["scan"][criterion]
                transcript = modes["transcript"][criterion]
                if scan is None or transcript is None:
                    outcome = "undetermined"
                else:
                    outcome = {(True, True): "both", (True, False): "scan_only",
                               (False, True): "transcript_only", (False, False): "neither"}[scan, transcript]
            pairs[criterion][outcome] += 1
    return dict(receipts=dict(sorted(receipts.items())), pairs=dict(pairs),
                fields=[dict(presentation=mode, field=name, counts=c)
                        for (mode, name), c in sorted(field_counts.items())])


def report(action):
    for batch in ("pilot", "repeat"):
        if not (STUDY / (batch + ".json")).exists():
            continue
        summary = summarize(batch, action == "progress")
        print(batch, summary["pairs"])
        target = STUDY / "evaluations" / (batch + "-paired.json")
        if action == "write":
            save(target, summary)
        elif action == "check":
            assert read(target) == summary


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("progress", "check", "write"))
    report(parser.parse_args().action)
