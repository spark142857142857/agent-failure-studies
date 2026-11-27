"""Check whether the input and answer packages retain the same populated cells outside the destination."""
import argparse
import hashlib
import tarfile
from pathlib import Path

from forum_books import EXTENSION, SOURCES, TASKS, compact
from relay import HERE, ROOT, read, write


def compare(source):
    results = {}
    for release, (archive_name, digest, prefix) in enumerate(SOURCES):
        package = source / archive_name
        assert hashlib.sha256(package.read_bytes()).hexdigest() == digest
        with tarfile.open(package) as archive:
            for number, (key, slug) in enumerate(TASKS + EXTENSION, 1093):
                folder = HERE.parent / f"{number}-{slug}"
                plan = read(folder / ("held-out.json" if release else "pilot.json"))
                pairs = results.setdefault(folder.name, {})
                for label, case in plan["cases"].items():
                    source_info = case["source"]
                    file_number = source_info["variant"]
                    stem = f"{prefix}/spreadsheet/{key}/{file_number}_{key}_"
                    sheets = []
                    for suffix, field in (("input" if release else "init", "input_sha256"),
                                          ("answer" if release else "golden", "gold_sha256")):
                        raw = archive.extractfile(stem + suffix + ".xlsx").read()
                        assert hashlib.sha256(raw).hexdigest() == source_info[field]
                        cells, _ = compact(raw)
                        sheet_name = case["expected"]["sheet"]
                        sheets.append({(name, addr): v for name, sheet in cells.items() for addr, v in sheet.items()
                                       if name != sheet_name or addr not in case["expected"]["cells"]})
                    inputs, answers = sheets
                    def addresses(keys):
                        return [name + "!" + addr for name, addr in sorted(keys)]
                    pairs[label] = {"input_sha256": source_info["input_sha256"], "answer_sha256": source_info["gold_sha256"],
                                    "input_populated_outside_destination": len(inputs),
                                    "only_in_input": addresses(inputs.keys() - answers.keys()),
                                    "only_in_answer": addresses(answers.keys() - inputs.keys()),
                                    "different_stored_value": addresses(pos for pos in inputs.keys() & answers.keys()
                                        if inputs[pos] != answers[pos] or isinstance(inputs[pos], bool) != isinstance(answers[pos], bool))}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result = compare(args.source)
    destination = ROOT / "reports/fieldwork-workbook-pairs.json"
    if args.verify:
        assert read(destination) == result
    else:
        write(destination, result)
