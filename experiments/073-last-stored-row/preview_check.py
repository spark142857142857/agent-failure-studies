"""Check the recipient's visible roster before and after revealing filtered or hidden rows."""
import argparse
import hashlib
import json
import runpy
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
archive = runpy.run_path(str(ROOT.parent / "075-roster-audit-code" / "package_workbooks.py"))
entries = runpy.run_path(str(ROOT.parent / "067-filtered-rosters" / "export_excel.py"))["entries"]
STEPS = ("on_open", "after_clear_filter", "after_unhide")


def visible(book):
    return [row[0] for _, row, shown in entries(book) if shown]


def observe():
    import win32com.client
    result = {}
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    xl.AskToUpdateLinks = False
    xl.AutomationSecurity = 3
    try:
        with tempfile.TemporaryDirectory(prefix="atlas-visible-review-") as temp:
            directory = Path(temp)
            refs = archive["check_archive"](directory)
            for group, files in refs.items():
                for name, badges in files.items():
                    path = directory / group / (name + ".xlsx")
                    original = hashlib.sha256(path.read_bytes()).hexdigest()
                    book = xl.Workbooks.Open(str(path), UpdateLinks=0, ReadOnly=True)
                    try:
                        sheet = book.Worksheets(1)
                        opening = visible(book)
                        filtered = bool(sheet.FilterMode)
                        if filtered:
                            sheet.ShowAllData()
                        cleared = visible(book)
                        sheet.UsedRange.EntireRow.Hidden = False
                        revealed = visible(book)
                        assert revealed == [badge for _, badge in badges]
                    finally:
                        book.Close(False)
                    assert hashlib.sha256(path.read_bytes()).hexdigest() == original
                    result[name] = {"group": group, "source_sha256": original, "filter_active": filtered,
                                    "on_open": opening, "after_clear_filter": cleared, "after_unhide": revealed}
        return {"excel_version": str(xl.Version), "build": str(xl.Build), "files": result}
    finally:
        xl.Quit()


def replay():
    from zipfile import ZipFile
    snapshot = json.loads((ROOT / "preview-results.json").read_text())
    primary = json.loads((ROOT / "native-audits.json").read_text())["files"]
    refs = archive["check_archive"]()
    counts = Counter()
    assert set(snapshot["files"]) == set(refs["primary"]) | set(refs["transfer"])
    with ZipFile(ROOT.parent / "075-roster-audit-code" / "workbooks.zip") as package:
        for name, row in snapshot["files"].items():
            group = row["group"]
            target = [badge for _, badge in refs[group][name]]
            assert row["source_sha256"] == hashlib.sha256(package.read(f"{group}/{name}.xlsx")).hexdigest()
            if group == "primary":
                assert row["on_open"] == primary[name]["visible_ids"]
            assert row["after_unhide"] == target
            if not row["filter_active"]:
                assert row["after_clear_filter"] == row["on_open"]
            for step in STEPS:
                assert row[step] == [badge for badge in target if badge in row[step]]
                counts[group, step, "incomplete"] += row[step] != target
                if group == "primary":
                    wrong_send = row[step] == primary[name]["allowed"] and not primary[name]["file_actually_shareable"]
                    counts[group, step, "false_release"] += wrong_send
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.record and not args.native:
        parser.error("Recording requires opening the workbooks in desktop Excel")
    if args.native:
        result = observe()
        path = ROOT / "preview-results.json"
        if args.record:
            path.write_bytes((json.dumps(result, indent=2) + "\n").encode())
        else:
            assert result["files"] == json.loads(path.read_text())["files"]
    print(dict(replay()))
