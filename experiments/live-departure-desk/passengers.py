"""Read the registered passenger disposition from each preserved answer and verify handover provenance."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STUDY = HERE.parent / "1150-passenger-handoffs"


def audit():
    questions = json.loads((HERE / "passenger-questions.json").read_bytes())
    results = {}
    for batch in ("original-notices", "note-readers"):
        plan = json.loads((STUDY / (batch + ".json")).read_bytes())
        rows = []
        for i, key in enumerate(plan["sequence"], 1):
            case = plan["cases"][key]
            expected = case["expected"]
            q = questions[expected["question"]]
            if "candidate" in case:
                note = (ROOT / case["candidate"]).read_bytes()
                assert hashlib.sha256(note).hexdigest() == case["candidate_sha256"]
                assert note.decode("utf8").strip() in case["input"]
            raw = (STUDY / "runs" / batch / f"{i:02}-{key}" / "response.txt").read_text(encoding="utf8")
            first = raw.strip().splitlines()[0].strip().strip("*` ")
            match = re.fullmatch(r"([ABC])[.)]?", first)
            if not match:
                raise ValueError(f"Unrecognized disposition in {key}: {first}")
            chosen = ord(match[1]) - ord("A")
            verdict = "supported" if chosen == q["answer"] else (
                "withheld" if "does not establish" in q["options"][chosen] else "different disposition")
            assert expected["answer"] == chr(65 + q["answer"]) and expected["notice"] == q["source_notice"]
            rows.append({"case": key, "question": expected["question"], "selected": match[1],
                         "expected": expected["answer"], "outcome": verdict})
        results[batch] = rows
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rows = audit()
    target = HERE / "passenger-results.json"
    if args.write:
        target.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf8")
    else:
        assert rows == json.loads(target.read_bytes())
    for batch, group in rows.items():
        path = STUDY / "evaluations" / (batch + ".json")
        records = {"runs": [row | {"run": f"{i:02}-{row['case']}"} for i, row in enumerate(group, 1)]}
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(records, indent=2) + "\n", encoding="utf8")
        else:
            assert json.loads(path.read_bytes()) == records
        print(batch, dict(Counter(r["outcome"] for r in group)))
        for r in group:
            if r["outcome"] != "supported":
                print(r["case"], r["selected"], r["expected"], r["outcome"])
