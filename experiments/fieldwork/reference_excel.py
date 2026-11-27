"""Recalculate the publisher's original answer packages without substituting an agent formula."""
import argparse
import hashlib
import tarfile
import tempfile
from pathlib import Path

from forum_books import EXTENSION, SOURCES, TASKS
from forum_excel import same, value
from forum_originals import office_input
from relay import HERE, read, write


def observe(excel, raw, path, case, baseline):
    reason = office_input(raw)
    if reason:
        return {"status": "unassessed", "reason": reason}
    path.write_bytes(raw)
    book = excel.Workbooks.Open(str(path), UpdateLinks=0, ReadOnly=True,
                                IgnoreReadOnlyRecommended=True, AddToMru=False)
    try:
        excel.CalculateFullRebuild()
        expected = case["expected"]
        sheet = book.Worksheets(expected["sheet"])
        changed = {}
        disputed = {}
        checked = 0
        for addr, cached in expected["cells"].items():
            cell = sheet.Range(addr)
            refreshed = value(cell)
            detail = {"cached": cached, "recalculated": refreshed,
                      "formula": str(cell.Formula2) if cell.HasFormula else None}
            checked += 1
            if not same(cached, refreshed):
                changed[addr] = detail
            if addr in baseline["differences"]:
                disputed[addr] = {**detail, "delivered": baseline["cells"][addr]}
        return {"status": "measured", "destination_cells": checked,
                "changed_on_recalculation": changed, "disputed_deliveries": disputed}
    finally:
        book.Close(False)


def collect(source, verify):
    import win32com.client
    excel = win32com.client.DispatchEx("Excel.Application")
    records = {}
    try:
        excel.Visible = False
        excel.DisplayAlerts = False
        excel.AskToUpdateLinks = False
        excel.AutomationSecurity = 3
        with tempfile.TemporaryDirectory(prefix="atlas-answer-") as temp:
            for release, (filename, digest, prefix) in enumerate(SOURCES):
                archive = source / filename
                assert hashlib.sha256(archive.read_bytes()).hexdigest() == digest
                with tarfile.open(archive) as handle:
                    for number, (key, slug) in enumerate(TASKS + EXTENSION, 1093):
                        folder = HERE.parent / f"{number}-{slug}"
                        plan = read(folder / ("held-out.json" if release else "pilot.json"))
                        first, = read(folder / "evaluations/pilot-files.json")["runs"]
                        variants = records.setdefault(folder, {})
                        for name, case in plan["cases"].items():
                            index = case["source"]["variant"]
                            suffix = "answer" if release else "golden"
                            member = f"{prefix}/spreadsheet/{key}/{index}_{key}_{suffix}.xlsx"
                            raw = handle.extractfile(member).read()
                            fingerprint = hashlib.sha256(raw).hexdigest()
                            assert fingerprint == case["source"]["gold_sha256"]
                            result = observe(excel, raw, Path(temp) / "answer.xlsx", case, first["tests"][name])
                            variants[name] = {"source_sha256": fingerprint, **result}
        for folder, variants in records.items():
            data = {"application": "Microsoft Excel", "build": str(excel.Build), "variants": variants}
            target = folder / "reference-recalculation.json"
            if verify:
                assert read(target) == data, target
            else:
                write(target, data)
        print(sum(len(v) for v in records.values()), "original answer packages checked.")
    finally:
        excel.Quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--verify", action="store_true")
    options = parser.parse_args()
    collect(options.source, options.verify)
