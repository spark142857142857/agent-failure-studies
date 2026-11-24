"""Inspect the CSV file the expense clerk actually saved."""
import csv
from pathlib import Path
import tempfile

from sampling import FIELDS


def read_export(raw):
    with tempfile.TemporaryDirectory(prefix="atlas-expense-form-") as folder:
        dest = Path(folder)/"posting.csv"
        dest.write_bytes(raw)
        try:
            with dest.open("r",encoding="utf-8",newline="") as f:
                rows = list(csv.reader(f,strict=True))
        except (ValueError, csv.Error):
            return {},False
    if not rows or rows[0]!=["field","amount"] or len(rows)!=4 or any(len(r)!=2 for r in rows[1:]):
        return {},False
    cells = dict(rows[1:])
    return cells,set(cells)==set(FIELDS)
