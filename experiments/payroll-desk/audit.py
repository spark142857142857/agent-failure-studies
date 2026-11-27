"""Compare displayed revision columns with their operands and with dated BLS news releases."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = "https://www.bls.gov/web/empsit/cesnaicsrev.htm"


def read_table(name):
    with (HERE / name).open(encoding="utf8", newline="") as f:
        return {r["month"]: {k: int(v) if v else None for k, v in r.items() if k != "month"} for r in csv.DictReader(f)}


def arithmetic(rows):
    checked = 0
    differences = []
    for month, row in rows.items():
        for adjustment in ("sa", "nsa"):
            for col, left, right in (("2_minus_1", "second", "first"), ("3_minus_2", "third", "second"),
                                     ("3_minus_1", "third", "first")):
                stated = row[adjustment + "_" + col]
                if stated is None:
                    continue
                derived = row[adjustment + "_" + left] - row[adjustment + "_" + right]
                checked += 1
                if stated != derived:
                    differences.append({"month": month, "series": adjustment, "column": col,
                                        "printed_thousands": stated, "calculated_thousands": derived})
    return checked, differences


def reconcile():
    rows = read_table("revisions.csv")
    older = read_table("historical-check.csv")
    if len(rows) != 300 or len(older) != 252 or set(rows) & set(older):
        raise ValueError("Missing or overlapping study months")
    n, differences = arithmetic(rows)
    old_n, old_diff = arithmetic(older)
    bulletins = json.loads((HERE / "bulletins.json").read_bytes())
    press_diff = []
    for day, issue in bulletins.items():
        if 1000 * rows[issue["headline_month"]]["sa_first"] != issue["headline_gain"]:
            raise ValueError(f"Headline disagrees at {day}")
        if issue["combined"] != sum(r["change"] for r in issue["revisions"]):
            raise ValueError(f"Bulletin's combined revision disagrees at {day}")
        for pos, change in enumerate(issue["revisions"]):
            row = rows[change["month"]]
            left, right, column = ("second", "third", "3_minus_2") if pos == 0 else ("first", "second", "2_minus_1")
            if [row["sa_" + left] * 1000, row["sa_" + right] * 1000] != [change["old"], change["now"]]:
                raise ValueError(f"Displayed estimates disagree at {day}")
            if change["now"] - change["old"] != change["change"]:
                raise ValueError(f"Bulletin arithmetic differs at {day}")
            if row["sa_" + column] * 1000 != change["change"]:
                press_diff.append({"release": day, "month": change["month"], "bulletin_jobs": change["change"],
                                   "revision_table_jobs": row["sa_" + column] * 1000})
    return {"table": TABLE, "primary_months": len(rows), "comparisons": n, "table_differences": differences,
            "historical_months": len(older), "historical_comparisons": old_n, "historical_differences": old_diff,
            "press_releases": len(bulletins), "individual_revisions_checked": 2 * len(bulletins), "source_disagreements": press_diff}


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = reconcile()
    path = HERE / "source-checks.json"
    if args.write:
        path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    elif json.loads(path.read_bytes()) != result:
        raise SystemExit("Source comparison differs")
    print(json.dumps(result))
