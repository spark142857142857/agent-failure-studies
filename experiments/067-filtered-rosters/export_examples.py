"""Publish the roster examples with local authorship and absolute directory metadata removed."""
import argparse
import re
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parent
NAMES=["concert-filter-workbook.xlsx","concert-filter-copy.xlsx","concert-hidden-copy.xlsx","concert-filter-csv.csv","walk-filter-workbook.xlsx"]


def publish(source,dest):
    if source.suffix==".csv":
        dest.write_bytes(source.read_bytes())
        return
    with ZipFile(source) as original, ZipFile(dest,"w") as output:
        for entry in original.infolist():
            data=original.read(entry)
            if entry.filename=="docProps/core.xml":
                data=re.sub(rb"<(dc:creator|cp:lastModifiedBy)\b[^>]*>[^<]*</\1>",rb"<\1></\1>",data)
            elif entry.filename=="xl/workbook.xml":
                data=re.sub(rb"<(?:[\w]+:)?absPath\b[^>]*/>",b"",data)
            output.writestr(entry,data)
    with ZipFile(source) as original, ZipFile(dest) as result:
        assert original.namelist()==result.namelist()
        for name in result.namelist():
            if name not in ("docProps/core.xml","xl/workbook.xml"):
                assert original.read(name)==result.read(name)
            assert not any(s in result.read(name).lower() for s in (b"file:///",b"c:\\users",b"c:/users",b"appdata"))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("deliveries",type=Path)
    ap.add_argument("--transfer-deliveries",type=Path,help="Directory containing the trail roster delivery")
    args=ap.parse_args()
    dest=ROOT/"examples"
    dest.mkdir(exist_ok=True)
    for filename in NAMES:
        publish(args.deliveries/filename,dest/filename)
    if args.transfer_deliveries:
        name="trail-filter-copy.xlsx"
        publish(args.transfer_deliveries/name,dest/name)
