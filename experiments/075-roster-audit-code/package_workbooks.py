"""Archive the 48 worksheets used for the native row-bound comparisons."""
import argparse
import io
import json
import runpy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "073-last-stored-row"
publish = runpy.run_path(str(ROOT.parent / "067-filtered-rosters" / "export_examples.py"))["publish"]
xml_badges = runpy.run_path(str(PREVIOUS / "layout_check.py"))["xml_badges"]


def inputs():
    native = json.loads((PREVIOUS / "native-audits.json").read_text())["files"]
    layouts = json.loads((PREVIOUS / "layout-results.json").read_text())["files"]
    primary = {k: [[i, badge] for i, badge in enumerate(v["xml_ids"], 2)] for k, v in native.items()}
    return {"primary": primary, "transfer": {k: v["xml_badges"] for k, v in layouts.items()}}


def check_archive(destination=None):
    refs = inputs()
    with ZipFile(ROOT / "workbooks.zip") as package:
        expected = {f"{group}/{name}.xlsx" for group, files in refs.items() for name in files}
        assert len(package.namelist()) == len(expected) and set(package.namelist()) == expected
        for group, files in refs.items():
            for name, badges in files.items():
                entry = f"{group}/{name}.xlsx"
                data = package.read(entry)
                assert xml_badges(io.BytesIO(data)) == badges, name
                if destination:
                    path = destination / entry
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(data)
    return refs


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("primary", type=Path)
    parser.add_argument("transfer", type=Path)
    args = parser.parse_args()
    directories = {"primary": args.primary, "transfer": args.transfer}
    with ZipFile(ROOT / "workbooks.zip", "w") as package:
        for group, files in inputs().items():
            for name in sorted(files):
                source = directories[group] / (name + ".xlsx")
                sanitized = io.BytesIO()
                publish(source, sanitized)
                entry = ZipInfo(f"{group}/{name}.xlsx", date_time=(2026, 11, 25, 0, 0, 0))
                package.writestr(entry, sanitized.getvalue(), compress_type=ZIP_DEFLATED)
    check_archive()
