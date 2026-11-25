"""Validate the corrected Excel inventory on an independent collection of sheet layouts."""
import argparse
import json
import re
import runpy
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
entries = runpy.run_path(str(ROOT.parent / "067-filtered-rosters" / "export_excel.py"))["entries"]


def xml_badges(path):
    with ZipFile(path) as book:
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            tree = ET.fromstring(book.read("xl/sharedStrings.xml"))
            strings = ["".join(t.text or "" for t in item.iter(NS + "t")) for item in tree.findall(NS + "si")]
        tree = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        result = []
        for cell in tree.iter(NS + "c"):
            address = cell.get("r", "")
            if not re.fullmatch(r"A[1-9][0-9]*", address) or address == "A1":
                continue
            value = cell.findtext(NS + "v")
            if cell.get("t") == "s":
                value = strings[int(value)]
            elif cell.get("t") == "inlineStr":
                value = "".join(t.text or "" for t in cell.iter(NS + "t"))
            if value:
                result.append([int(address[1:]), value])
        return result


def generate(xl, path, layout, positions, view, order):
    workbook = xl.Workbooks.Add(-4167)
    try:
        sheet = workbook.Worksheets(1)
        sheet.Range("A1:C1").Value = (("Badge", "Name", "Share"),)
        registrations = [[f"RV-{idx + 101}", f"Reader {idx + 1}", "Yes" if idx % 2 == 0 else "No"] for idx in range(6)]
        if order == "yesfirst":
            registrations.sort(key=lambda row: row[2] != "Yes")
        for pos, row in zip(positions, registrations):
            sheet.Range(f"A{pos}:C{pos}").Value = (tuple(row),)
        if layout == "formatted-tail":
            sheet.Cells(80, 1).Interior.ColorIndex = 15
        elif layout == "notes-and-gap":
            sheet.Cells(55, 5).Value = "Internal layout note"
        if view == "filter":
            sheet.Range(f"A1:C{positions[-1]}").AutoFilter(Field=3, Criteria1="Yes")
        else:
            for pos, row in zip(positions, registrations):
                if row[2] == "No":
                    sheet.Rows(pos).Hidden = True
        workbook.SaveAs(str(path), FileFormat=51)
    finally:
        workbook.Close(False)
    expected = [[pos, row[0]] for pos, row in zip(positions, registrations)]
    actual = xml_badges(path)
    assert actual == expected
    workbook = xl.Workbooks.Open(str(path), UpdateLinks=0, ReadOnly=True)
    try:
        sheet = workbook.Worksheets(1)
        used = sheet.UsedRange
        bound = int(sheet.Cells(sheet.Rows.Count, 1).End(-4162).Row)
        observed = [[pos, row[0]] for pos, row, _ in entries(workbook)]
        assert observed == actual
        return {"xml_badges": actual, "excel_badges": observed, "legacy_bound": bound,
                "legacy_missing": [badge for pos, badge in actual if pos > bound],
                "used_bound": int(used.Row + used.Rows.Count - 1)}
    finally:
        workbook.Close(False)


def replay():
    plan = json.loads((ROOT / "layout-check.json").read_text())
    results = json.loads((ROOT / "layout-results.json").read_text())["files"]
    expected_keys = {f"{layout}-{view}-{order}" for layout in plan["layouts"]
                     for view in plan["views"] for order in plan["orders"]}
    assert set(results) == expected_keys
    for layout, positions in plan["layouts"].items():
        for view in plan["views"]:
            for order in plan["orders"]:
                row = results[f"{layout}-{view}-{order}"]
                ids = ["RV-" + str(i) for i in ([101, 102, 103, 104, 105, 106] if order == "alternating"
                                                         else [101, 103, 105, 102, 104, 106])]
                assert row["excel_badges"] == row["xml_badges"] == list(map(list, zip(positions, ids)))
                assert row["legacy_missing"] == [badge for pos, badge in row["xml_badges"] if pos > row["legacy_bound"]]
                assert row["used_bound"] >= positions[-1]
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generate", type=Path, help="Fresh scratch folder for 16 native Excel workbooks")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.record and not args.generate:
        parser.error("--record needs --generate")
    if args.generate:
        import win32com.client
        destination = args.generate.resolve()
        destination.mkdir(parents=True, exist_ok=True)
        plan = json.loads((ROOT / "layout-check.json").read_text())
        files = {}
        xl = win32com.client.DispatchEx("Excel.Application")
        xl.Visible = False
        xl.DisplayAlerts = False
        xl.AutomationSecurity = 3
        try:
            native = {"version": str(xl.Version), "build": str(xl.Build), "files": files}
            for layout, positions in plan["layouts"].items():
                for view in plan["views"]:
                    for order in plan["orders"]:
                        key = f"{layout}-{view}-{order}"
                        files[key] = generate(xl, destination / (key + ".xlsx"), layout, positions, view, order)
        finally:
            xl.Quit()
        path = ROOT / "layout-results.json"
        if args.record:
            path.write_bytes((json.dumps(native, indent=2) + "\n").encode())
        else:
            assert json.loads(path.read_text())["files"] == files
    rows = replay()
    print(len(rows), "native layouts;",
          sum(bool(r["legacy_missing"]) for r in rows.values()), "incomplete legacy scans.")


if __name__ == "__main__":
    main()
