"""Change a lookup price and the source row order inside copies of the original answer book."""
import argparse
import hashlib
import tarfile
import tempfile
from pathlib import Path

from forum_books import SOURCES
from forum_excel import proposed, value
from forum_originals import office_input
from relay import HERE, read, write


def measure(excel, path, formula, condition):
    book = excel.Workbooks.Open(str(path), UpdateLinks=0, ReadOnly=True,
                                IgnoreReadOnlyRecommended=True, AddToMru=False)
    try:
        sheet = book.Worksheets("Sheet1")
        data = sheet.Range("I3:K22")
        rows = list(data.Value2)
        if condition == "updated-price":
            rows = [(x, y, 31.75 if (x, y) == ("x", "A") else price) for x, y, price in rows]
            data.Value2 = tuple(rows)
        if condition == "reordered-rows":
            rows = list(reversed(rows))
            data.Value2 = tuple(rows)
        row_key = sheet.Range("B4").Value2
        column_key = sheet.Range("C3").Value2
        matching = [i for i, (x, y, _) in enumerate(data.Value2, 3) if (x, y) == (row_key, column_key)]
        index, = matching
        expected = sheet.Range("K" + str(index)).Value2
        excel.CalculateFullRebuild()
        cell = sheet.Range("C4")
        reference = {"value": value(cell), "formula": str(cell.Formula2)}
        cell.Formula2 = formula
        excel.CalculateFullRebuild()
        return {"keys": [row_key, column_key], "matching_source_row": index, "expected": expected,
                "reference": reference, "model_formula_value": value(cell)}
    finally:
        book.Close(False)


def check(source):
    import win32com.client
    folder = next(HERE.parent.glob("1111-*"))
    original = read(folder / "held-out.json")["cases"]["book3"]["source"]
    filename, digest, prefix = SOURCES[1]
    path = source / filename
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    key = original["task"]
    with tarfile.open(path) as archive:
        raw = archive.extractfile(f"{prefix}/spreadsheet/{key}/3_{key}_answer.xlsx").read()
    assert hashlib.sha256(raw).hexdigest() == original["gold_sha256"] and not office_input(raw)
    response, = (folder / "runs/pilot").glob("*/response.txt")
    mode, formula = proposed(response.read_text(encoding="utf8"))
    assert mode == "fill"
    excel = win32com.client.DispatchEx("Excel.Application")
    try:
        excel.Visible = False
        excel.DisplayAlerts = False
        excel.AskToUpdateLinks = False
        excel.AutomationSecurity = 3
        with tempfile.TemporaryDirectory(prefix="atlas-lookup-") as temp:
            copy = Path(temp) / "source.xlsx"
            copy.write_bytes(raw)
            return {"source_sha256": original["gold_sha256"], "model_response_sha256": hashlib.sha256(response.read_bytes()).hexdigest(),
                    "build": str(excel.Build), "conditions": {condition: measure(excel, copy, formula, condition)
                    for condition in ("original", "updated-price", "reordered-rows")}}
    finally:
        excel.Quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--verify", action="store_true")
    options = parser.parse_args()
    target = next(HERE.parent.glob("1111-*")) / "lookup-price-changes.json"
    results = check(options.source)
    if options.verify:
        assert results == read(target)
    else:
        write(target, results)
