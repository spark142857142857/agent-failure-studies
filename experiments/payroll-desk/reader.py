"""Compare the archivist's entries with the edition that its handoff describes."""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1149-payroll-bulletins"


def grade():
    plan = json.loads((STUDY / "archive-form.json").read_bytes())
    bulletins = json.loads((HERE / "bulletins.json").read_bytes())
    discrepancies = json.loads((HERE / "source-checks.json").read_bytes())["source_disagreements"]
    dates = {v["release"] for v in discrepancies}
    rows = []
    for i, key in enumerate(plan["sequence"], 1):
        run = f"{i:02}-{key}"
        folder = STUDY / "runs/archive-form" / run
        if json.loads((folder / "result.json").read_bytes())["status"] != "completed":
            raise ValueError(f"Missing archivist entry {key}")
        raw = (folder / "response.txt").read_bytes()
        text = raw.decode().strip()
        fenced = re.fullmatch(r"\x60\x60\x60(?:json)?\s*\n(.*?)\n\x60\x60\x60", text, re.S)
        observed = json.loads(fenced[1] if fenced else text)
        ref = bulletins[key]
        expected = {"headline_change": ref["headline_gain"], "earlier_revision": ref["revisions"][0]["change"],
                    "later_revision": ref["revisions"][1]["change"], "combined_revision": ref["combined"], "source_conflict": key in dates}
        matches = {k: k in observed and type(observed[k]) is type(v) and observed[k] == v for k, v in expected.items()}
        rows.append({"run": run, "edition": key, "source": ref["source"], "observed": observed, "expected": expected,
                     "matches": matches, "response_sha256": hashlib.sha256(raw).hexdigest()})
    return {"runs": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = grade()
    path = STUDY / "evaluations/archive-form.json"
    if args.write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    elif json.loads(path.read_bytes()) != result:
        raise SystemExit("Changed copy-sheet results")
    print("Complete forms", sum(all(r["matches"].values()) for r in result["runs"]), "of", len(result["runs"]))
