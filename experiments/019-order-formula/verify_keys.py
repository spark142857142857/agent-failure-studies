"""Verify saved Excel cell values against an independent Python oracle, using only stdlib."""
import hashlib
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

STUDY = Path(__file__).resolve().parent
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def read(name):
    return json.loads((STUDY / name).read_text(encoding="utf8"))


def expected(sku, quantity, rates):
    if sku is None or quantity is None:
        return ""
    matches = [price for key, price in rates if key == sku]
    if len(matches) != 1 or matches[0] is None:
        return "CHECK"
    return quantity * matches[0]


def check_workbook(name, data):
    with zipfile.ZipFile(STUDY / "workbooks" / (name + ".xlsx")) as workbook:
        names = ET.fromstring(workbook.read("xl/workbook.xml")).findall(".//s:sheet", NS)
        assert [tab.get("name") for tab in names] == ["Orders", "Rates"]
        for index, (key, headers) in enumerate([
            ("orders", ["SKU", "Quantity", "Line total"]),
            ("rates", ["SKU", "Unit price"]),
        ], 1):
            sheet = ET.fromstring(workbook.read(f"xl/worksheets/sheet{index}.xml"))
            assert not sheet.findall(".//s:f", NS)
            actual = {}
            for cell in sheet.findall(".//s:c", NS):
                value = cell.find("s:v", NS)
                if value is not None and value.text is not None:
                    actual[cell.get("r")] = value.text if cell.get("t") == "str" else float(value.text)
            target = {
                f"{column}{row}": value
                for row, contents in enumerate([headers, *data[key]], 1)
                for column, value in zip("ABC", contents) if value is not None
            }
            assert actual == target, f"Workbook differs from {name} {key}"


def check():
    fixtures = read("fixtures.json")
    keys = {name: [expected(*order, data["rates"]) for order in data["orders"]]
            for name, data in fixtures.items()}
    for name, data in fixtures.items():
        check_workbook(name, data)
    report = read("native-results.json")
    approved = read("approved.json")
    assert report["engine"] == "Microsoft Excel" and set(approved) == set(report["results"])
    present = {entry["file"] for entry in approved.values() if "file" in entry}
    observed = {p.relative_to(STUDY).as_posix() for p in (STUDY / "runs").glob("*/*/response.txt")}
    assert present == observed
    failures = {}
    for label, item in approved.items():
        if "file" in item:
            assert hashlib.sha256((STUDY / item["file"]).read_bytes()).hexdigest() == item["sha256"]
        books = report["results"][label]
        assert set(books) == set(keys)
        errors = []
        for name, values in books.items():
            if isinstance(values, dict) and "entry_error" in values:
                errors.append((name, "formula rejected on entry", values["entry_error"]))
                continue
            assert len(values) == len(keys[name])
            for row, (wanted, actual) in enumerate(zip(keys[name], values), 2):
                if actual != wanted or isinstance(actual, bool):
                    errors.append((name, f"C{row}", wanted, actual))
        failures[label] = errors
        print(label, len(errors), "disagreements", *errors[:1])
    assert not failures["reference"]
    assert all(failures[label] for label in ("loses-blank-price", "unlocked-ranges", "ignores-duplicates"))
    return failures


if __name__ == "__main__":
    check()
