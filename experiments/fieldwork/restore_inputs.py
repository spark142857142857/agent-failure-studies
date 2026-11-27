"""Recalculate a reference on its own inputs and again after restoring the inputs the agent saw."""
import argparse
import hashlib
import tarfile
import tempfile
from pathlib import Path

from forum_books import SOURCES
from forum_excel import value
from forum_originals import office_input
from relay import ROOT, read, write


def checks(source):
    import win32com.client
    excel = win32com.client.DispatchEx("Excel.Application")
    try:
        excel.Visible = False
        excel.DisplayAlerts = False
        excel.AskToUpdateLinks = False
        excel.AutomationSecurity = 3
        pairs = read(ROOT / "reports/fieldwork-workbook-pairs.json")
        results = {}
        with tempfile.TemporaryDirectory(prefix="atlas-restore-cells-") as temp:
            for release, (filename, expected_digest, prefix) in enumerate(SOURCES):
                archive = source / filename
                assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected_digest
                with tarfile.open(archive) as handle:
                    for study, variants in pairs.items():
                        folder = ROOT / "experiments" / study
                        plan = read(folder / ("held-out.json" if release else "pilot.json"))
                        for label, c in plan["cases"].items():
                            pair = variants[label]
                            assert not pair["only_in_input"] and not pair["only_in_answer"]
                            addresses = pair["different_stored_value"]
                            if not addresses:
                                continue
                            src = c["source"]
                            suffix = "answer" if release else "golden"
                            index, key = src["variant"], src["task"]
                            member = f"{prefix}/spreadsheet/{key}/{index}_{key}_{suffix}.xlsx"
                            raw = handle.extractfile(member).read()
                            assert hashlib.sha256(raw).hexdigest() == src["gold_sha256"] and not office_input(raw)
                            path = Path(temp) / "answer.xlsx"
                            path.write_bytes(raw)
                            book = excel.Workbooks.Open(str(path), UpdateLinks=0, ReadOnly=True, AddToMru=False)
                            try:
                                expected = c["expected"]
                                sheet = book.Worksheets(expected["sheet"])
                                def report_cells():
                                    excel.CalculateFullRebuild()
                                    return {a: value(sheet.Range(a)) for a in expected["cells"]}
                                baseline = report_cells()
                                updates = {}
                                for pos in addresses:
                                    name, addr = pos.rsplit("!", 1)
                                    cell = book.Worksheets(name).Range(addr)
                                    original = expected["inputs"][name][addr]
                                    updates[pos] = {"in_reference":value(cell),"in_input":original}
                                    cell.Value2 = original
                                result = {"restored_cells":updates,"before":baseline,"after":report_cells()}
                                results.setdefault(study,{})[label] = result
                            finally:
                                book.Close(False)
        return results
    finally:
        excel.Quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = checks(args.source)
    output = ROOT / "reports/fieldwork-restored-answers.json"
    if args.verify:
        assert read(output) == data
    else:
        write(output, data)
