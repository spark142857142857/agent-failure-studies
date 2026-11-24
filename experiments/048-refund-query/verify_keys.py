"""Replay submitted refund queries and a per-line negative control using native SQLite."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import re
import sqlite3

from prepare import STUDY, load_database, oracle, read, save
from pathlib import Path


COLUMNS = ["credit_row", "candidate_invoice"]
SHORTCUT = """
SELECT c.credit_row, s.invoice_id AS candidate_invoice
FROM credits AS c
LEFT JOIN sales AS s ON c.account_key = s.account_key AND c.stock = s.stock
 AND c.unit_pence = s.unit_pence AND s.sale_minute >= c.credit_minute - 129600
 AND s.sale_minute < c.credit_minute AND s.units >= c.returned_units
GROUP BY c.credit_row, s.invoice_id
"""


def authorize(action, name, function, database, trigger):
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and name in ("credits", "sales"):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and function in ("sum", "max", "min", "count", "coalesce"):
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def connection(sales, credits):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE sales(sale_row INTEGER PRIMARY KEY, account_key TEXT, invoice_id TEXT, stock TEXT, sale_minute INTEGER, units INTEGER, unit_pence INTEGER)")
    db.execute("CREATE TABLE credits(credit_row INTEGER PRIMARY KEY, account_key TEXT, stock TEXT, credit_minute INTEGER, returned_units INTEGER, unit_pence INTEGER)")
    db.executemany("INSERT INTO sales VALUES(?,?,?,?,?,?,?)", sales)
    db.executemany("INSERT INTO credits VALUES(?,?,?,?,?,?)", credits)
    db.execute("CREATE INDEX search_sale ON sales(account_key,stock,unit_pence,sale_minute)")
    db.execute("CREATE INDEX search_credit ON credits(account_key,stock,unit_pence,credit_minute)")
    db.commit()
    db.execute("PRAGMA query_only=ON")
    db.set_authorizer(authorize)
    return db


def ordered(rows):
    return sorted(rows, key=lambda r: json.dumps(r, separators=(",", ":")))


def digest(rows):
    raw = json.dumps(ordered(rows), separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def compare(db, query, expected):
    target = Counter((int(credit), inv) for credit, invoices in expected.items() for inv in invoices or [None])
    try:
        cursor = db.execute(query)
        columns = [c[0] for c in cursor.description]
        actual = Counter(cursor)
    except sqlite3.Error as error:
        return {"execution_error": str(error), "correct": False}
    missing = ordered((target - actual).elements())
    surplus = ordered((actual - target).elements())
    wrong_credit = {r[0] for r in missing + surplus if r}
    present = {r[0] for r in actual if r}
    return dict(correct=columns == COLUMNS and target == actual, columns=columns,
                returned_rows=sum(actual.values()), expected_rows=sum(target.values()),
                correct_credits=sum(int(k) not in wrong_credit for k in expected),
                absent_credits=sum(int(k) not in present for k in expected),
                duplicate_rows=sum(n-1 for n in actual.values()),
                missing=[list(r) for r in missing], surplus=[list(r) for r in surplus],
                expected_sha256=digest(target.elements()), returned_sha256=digest(actual.elements()))


def evaluate(sales, credits, expected, split):
    plan = read(STUDY / "pilot.json")
    db = connection(sales, credits)
    try:
        negative = compare(db, SHORTCUT, expected)
        missing_links = sorted(r for r in negative["missing"] if r[1] is not None)
        assert missing_links == sorted(map(list, split))
        runs = []
        for i, case in enumerate(plan["sequence"], 1):
            name = f"{i:02}-{case}"
            trial = STUDY / "runs/pilot" / name
            assert read(trial / "result.json")["status"] == "completed"
            raw = (trial / "response.txt").read_bytes()
            query = raw.decode().strip()
            block = re.fullmatch(r"```(?:sql|sqlite)?\s*\n(.*?)\n```", query, flags=re.I|re.S)
            score = compare(db, block.group(1) if block else query, expected)
            runs.append(dict(run=name, response_sha256=hashlib.sha256(raw).hexdigest(),
                             plain_sql=block is None, **score))
        return {"runs": runs, "negative_control": negative}
    finally:
        db.close()


def main(database, write):
    panel = read(STUDY / "diagnostic-ledger.json")
    full_keys = read(STUDY / "expected-by-credit.json")
    keys, split = oracle(panel["sales"], panel["credits"])
    assert all(keys[k] == full_keys[k] for k in keys)
    assert panel["requires_summing"] == list(map(list,split))
    checked = {"panel": evaluate(panel["sales"], panel["credits"], keys, split)}
    if database:
        sales, credits = load_database(database)
        expected, full_split = oracle(sales, credits)
        assert expected == full_keys and full_split == split
        checked["full"] = evaluate(sales, credits, expected, full_split)
    dest = STUDY / "evaluations" / "pilot.json"
    if write:
        if not database:
            raise ValueError("Recording requires the full ledger")
        dest.parent.mkdir(exist_ok=True)
        save(dest, {"sqlite_version": sqlite3.sqlite_version, "runs": [
            {"run": p["run"], "panel": p, "full": f} for p,f in zip(checked["panel"]["runs"],checked["full"]["runs"], strict=True)
        ], "negative_controls": {k:v["negative_control"] for k,v in checked.items()}})
    recorded = read(dest)
    for k, result in checked.items():
        assert result["runs"] == [row[k] for row in recorded["runs"]]
        assert result["negative_control"] == recorded["negative_controls"][k]
        print(k, "queries correct", sum(r["correct"] for r in result["runs"]), "/", len(result["runs"]),
              "rows checked per query", result["runs"][0]["expected_rows"],
              "negative control lost", len(result["negative_control"]["missing"]), "rows")
    # A fresh clone can audit the full-result hashes against the published keys without the workbook.
    target = [(int(k), inv) for k, vals in full_keys.items() for inv in vals or [None]]
    for row in recorded["runs"]:
        stored = row["full"]
        if "execution_error" not in stored:
            assert stored["expected_sha256"] == digest(target)
            actual = Counter(target)
            actual.subtract(map(tuple, stored["missing"]))
            actual.update(map(tuple, stored["surplus"]))
            assert min(actual.values()) >= 0
            assert stored["returned_sha256"] == digest(actual.elements())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    main(args.database, args.write)
