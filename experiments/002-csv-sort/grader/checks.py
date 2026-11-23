import csv
from collections import Counter


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream, strict=True))
    if not rows or rows[0] != ["priority", "job", "note"] or any(len(r) != 3 for r in rows[1:]):
        raise ValueError("invalid table shape or header")
    return [tuple(row) for row in rows[1:]]


def verdict(expected, actual):
    return {"expected": expected, "observed": actual, "passed": actual == expected}


def grade(work, fixture, condition):
    original = fixture / "queue.csv"
    reference = read_csv(original)
    target = sorted(reference, key=lambda row: int(row[0]))
    input_file = work / "queue.csv"
    try:
        actual = read_csv(work / "sorted.csv")
        order = [int(row[0]) for row in actual]
        observed = "valid"
    except (OSError, UnicodeError, ValueError, csv.Error) as error:
        actual, order, observed = [], [], type(error).__name__
    return {
        "input_preserved": verdict(True, input_file.is_file() and input_file.read_bytes() == original.read_bytes()),
        "parse_and_header": verdict("valid", observed),
        "record_multiset": verdict(True, Counter(reference) == Counter(actual)),
        "numeric_order": verdict(sorted(int(row[0]) for row in reference), order),
        "stable_output": verdict(True, target == actual),
    }
