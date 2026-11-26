"""Check literal CSV, saved native values, collisions, and the shipped Excel pair."""
import argparse
import hashlib
import json
import zipfile
from collections import Counter
from decimal import Decimal
from xml.etree import ElementTree as ET
from deliveries import STUDY, deliveries, read


def sheet(path):
    ns = {"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as book:
        if "docProps/core.xml" in book.namelist():
            properties = ET.fromstring(book.read("docProps/core.xml"))
            for prop in properties:
                if prop.tag.rsplit("}", 1)[-1] in {"creator", "lastModifiedBy"}:
                    assert not (prop.text or "").strip(), "Published example contains an Office profile name"
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            table = ET.fromstring(book.read("xl/sharedStrings.xml"))
            strings = ["".join(x.itertext()) for x in table.findall("x:si",ns)]
        root = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        rows = []
        for row in root.findall("x:sheetData/x:row",ns)[1:]:
            cells = []
            for c in row.findall("x:c",ns):
                typ = c.get("t","n")
                val = c.findtext("x:v",namespaces=ns)
                cells.append(strings[int(val)] if typ=="s" else float(val) if typ=="n" else val)
            rows.append(cells)
        return rows


def main(write):
    manifest = deliveries()
    native = read(STUDY/"native-observations.json")
    by_key = {(d["run"],d["mode"]):d["rows"] for d in native["deliveries"]}
    assert len(by_key) == len(native["deliveries"]) == 2*sum(d["eligible"] for d in manifest)
    reports = []
    for d in manifest:
        result = dict(run=d["run"],csv_exact=d["eligible"])
        if d["eligible"]:
            for mode in ("default","typed"):
                actual = by_key[d["run"],mode]
                expected = d["rows"][1:]
                assert len(actual)==len(expected)
                ids = []
                matched_type = lexical = display = 0
                for r,(ident,item,qty) in zip(actual,expected):
                    assert r["item"]==item and r["quantity"]==int(qty) and r["quantity_type"]=="Double"
                    stored = r["id"]
                    ids.append((r["id_type"],stored))
                    matched_type += isinstance(stored,str) and stored==ident
                    rendered = format(Decimal(str(stored)),"f").partition(".")[0] if not isinstance(stored,str) else stored
                    lexical += rendered==ident
                    display += r["display"]==ident
                duplicates = sum(n*(n-1)//2 for n in Counter(ids).values())
                result[mode] = dict(cells=len(actual),exact_text=matched_type,lexical=lexical,
                                    display_exact=display,colliding_pairs=duplicates)
        reports.append(result)
    exemplar = manifest[0]
    sample = STUDY/"example"
    assert hashlib.sha256((sample/"orders.csv").read_bytes()).hexdigest()==exemplar["sha256"]
    for mode in ("default","typed"):
        actual = by_key[exemplar["run"],mode]
        assert sheet(sample/(mode+".xlsx")) == [[r["id"],r["item"],r["quantity"]] for r in actual]
    dest = STUDY/"evaluations/pilot.json"
    data = {"runs":reports}
    if write:
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes((json.dumps(data,indent=2)+"\n").encode())
    else:
        assert data==read(dest)
    for mode in ("default","typed"):
        total=Counter()
        for r in reports:
            if mode in r:
                total.update(r[mode])
        print(mode,dict(total))
    if (STUDY/"import-observations.json").exists():
        from verify_imports import verify
        print(verify())
    from column_contract import verify as verify_columns
    from header_variants import replay as verify_headers
    verify_columns()
    verify_headers()

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
