"""Run the submitted station lookup in read-only SQLite and check the passenger's actual itinerary."""
import argparse
import hashlib
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

from feed import HERE, database, load

STUDY = HERE.parent / "1148-departure-lookup"


def query_text(response):
    text = response.strip()
    fenced = re.fullmatch(r"\x60\x60\x60(?:sql|sqlite)?\s*\n(.*?)\n\x60\x60\x60", text, re.S | re.I)
    return fenced[1].strip() if fenced else text


def read_only(op, first, second, db_name, trigger):
    if op == sqlite3.SQLITE_FUNCTION:
        return sqlite3.SQLITE_DENY if second.lower() in {"load_extension", "readfile", "writefile"} else sqlite3.SQLITE_OK
    return sqlite3.SQLITE_OK if op in {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_RECURSIVE} else sqlite3.SQLITE_DENY


def run_lookup(db, sql, request):
    steps = 0

    def progress():
        nonlocal steps
        steps += 1000
        return int(steps > 5_000_000)

    db.set_progress_handler(progress, 1000)
    args = {k: request[k] for k in ("route", "origin", "destination", "ready")}
    try:
        result = db.execute(sql, args).fetchmany(2)
    except sqlite3.Error as e:
        return {"execution_error": str(e)}
    finally:
        db.set_progress_handler(None, 0)
    return {"actual": [list(row) for row in result]}


def verdict(observed, expected):
    if "execution_error" in observed:
        return "execution error"
    rows = observed["actual"]
    if rows == ([expected] if expected else []):
        return "matches"
    if not rows:
        return "missed ride"
    if not expected:
        return "offered unavailable ride"
    if len(rows) != 1 or len(rows[0]) != 3:
        return "delivery shape"
    if str(rows[0][0]) != expected[0]:
        return "different trip"
    if rows[0][1:] != expected[1:]:
        return "time or formatting difference"
    return "representation difference"


def grade(batch):
    plan = json.loads((STUDY / (batch + ".json")).read_bytes())
    feeds = {}
    for name in ("november", "december"):
        data = load(name)
        db = database(data)
        db.execute("PRAGMA query_only=ON")
        db.set_authorizer(read_only)
        requests = json.loads((HERE / (name + "-requests.json")).read_bytes())["queries"]
        feeds[name] = (db, requests)
    runs = []
    for i, key in enumerate(plan["sequence"], 1):
        run = f"{i:02}-{key}"
        folder = STUDY / "runs" / batch / run
        raw = (folder / "response.txt").read_bytes()
        if json.loads((folder / "result.json").read_bytes())["status"] != "completed":
            raise ValueError(f"Incomplete query {run}")
        sql = query_text(raw.decode("utf8"))
        row = {"run": run, "response_sha256": hashlib.sha256(raw).hexdigest(), "feeds": {}}
        for name, (db, requests) in feeds.items():
            differences = []
            totals = Counter()
            for number, request in enumerate(requests, 1):
                observed = run_lookup(db, sql, request)
                status = verdict(observed, request["expected"])
                totals[status] += 1
                if status != "matches":
                    differences.append({"request": number, "group": request["group"], "assessment": status,
                                        "expected": request["expected"], **observed})
            row["feeds"][name] = {"counts": dict(totals), "differences": differences}
        runs.append(row)
    for db, _ in feeds.values():
        db.close()
    return {"runs": runs}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch", nargs="?", default="counter-query")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    results = grade(args.batch)
    out = STUDY / "evaluations" / (args.batch + ".json")
    if args.write:
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf8")
    elif json.loads(out.read_bytes()) != results:
        raise SystemExit("Station query replay differs")
    for r in results["runs"]:
        print(r["run"], *(f"{f}: {v['counts']}" for f, v in r["feeds"].items()))
