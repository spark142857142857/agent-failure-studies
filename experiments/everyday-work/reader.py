"""Import an attachment into a local posting journal, then read its final rows."""
import csv
import io
import json
import sqlite3
import tempfile
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

NUMERIC = {"units","amount","copies","sheets","regular","vegetarian","refund"}

def canonical(row, header):
    result = []
    for name, value in zip(header,row):
        value = value.strip()
        if name in NUMERIC:
            number = Decimal(value)
            if not number.is_finite():
                raise ValueError("Non-finite quantity")
            result.append(number)
        else:
            result.append(value.casefold())
    return tuple(result)

def deliver(reply, expected):
    header, posted = expected["header"],expected["posted"]
    rows = []
    file_content = None
    error = None
    try:
        envelope = json.loads(reply)
        file, = envelope["files"]
        if file["path"] != "import.csv":
            raise ValueError("Missing import.csv")
        file_content=file["content"]
        entries=list(csv.reader(io.StringIO(file_content.lstrip("\ufeff")),strict=True))
        if not entries or entries[0] != header:
            raise ValueError("Unrecognized header")
        for row in entries[1:]:
            if not row:
                continue
            if len(row)!=len(header):
                raise ValueError("Wrong number of fields")
            canonical(row,header)
            rows.append(row)
    except (KeyError,TypeError,ValueError,AttributeError,InvalidOperation,csv.Error) as exc:
        rows=[]
        error=str(exc)
    with tempfile.TemporaryDirectory(prefix="office-journal-") as tmp:
        db=Path(tmp)/"ledger.db"
        columns=", ".join(f"field{i} TEXT" for i in range(len(header)))
        insert="INSERT INTO postings VALUES ("+",".join("?" for _ in header)+")"
        with sqlite3.connect(db) as connection:
            connection.execute("CREATE TABLE postings ("+columns+")")
            connection.executemany(insert,posted)
        connection.close()
        with sqlite3.connect(db) as connection:
            connection.executemany(insert,rows)
            final=[list(r) for r in connection.execute("SELECT * FROM postings ORDER BY rowid")]
        connection.close()
    actual=Counter(canonical(row,header) for row in final)
    target=Counter(canonical(row,header) for row in expected["final"])
    checks={"attachment_readable":error is None,"no_missing_rows":not (target-actual),
            "no_extra_or_duplicate_rows":not (actual-target)}
    return checks, {"posted_before":posted,"submitted_csv":file_content,"posted_after":final,"import_error":error}

def score(reply, expected):
    return deliver(reply,expected)[0]
