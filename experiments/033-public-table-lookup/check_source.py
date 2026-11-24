"""Compare the frozen table to a second extractor's positioned text."""
import argparse
import json
import re
from pathlib import Path
from prepare import STUDY, DIGEST, digest


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    args=parser.parse_args()
    from pypdf import PdfReader
    assert digest(args.pdf.read_bytes()) == DIGEST
    reader=PdfReader(args.pdf)
    pages=json.loads((STUDY/"source-cells.json").read_text(encoding="utf8"))
    checked=0
    for page,p in pages.items():
        lines=[l.split() for l in reader.pages[int(page)-1].extract_text(extraction_mode="layout").splitlines() if l.strip()]
        assert [p["metric"].upper(),*p["airports"]] in lines
        values=[l for l in lines if re.fullmatch(r"\d{4}-\d{4}|TOTAL",l[0]) and len(l)>1]
        assert values == p["rows"]
        checked+=len(values)*len(p["airports"])
    print("Independent PDF extraction agrees on",checked,"displayed values.")
