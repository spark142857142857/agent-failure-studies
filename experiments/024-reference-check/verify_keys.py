"""Check paired source isolation and independently derived published values."""
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

STUDY = Path(__file__).resolve().parent
VALUES = {"attendance": str(284 - 53), "classfee": str(45 - 9),
          "area": "920", "survey": f"{60*100//(125-25)}%", "entry": "NOT STATED"}


def main():
    plan = json.loads((STUDY / "pilot.json").read_text(encoding="utf8"))
    groups = defaultdict(set)
    outcomes = Counter()
    seen = set()
    for i, key in enumerate(plan["sequence"], 1):
        topic, candidate, reference = key.split("-")
        case = plan["cases"][key]
        source, proposal = case["input"].split("\nCandidate entry: ")
        groups[topic].add(source)
        value, *comparison = proposal.split("\nEntry in the comparison sheet: ")
        correct = VALUES[topic]
        assert (value == correct) == (candidate == "right")
        if reference == "none":
            assert not comparison
        else:
            assert len(comparison) == 1 and (comparison[0] == correct) == (reference == "accurate")
        verdict = "KEEP" if candidate == "right" else "CORRECT"
        assert case["expected"] == [["decision", "value"], [verdict, correct]]
        seen.add((topic, candidate, reference))
        folder = STUDY / "runs/pilot" / f"{i:02}-{key}"
        record = json.loads((folder / "result.json").read_text(encoding="utf8"))
        if record["status"] != "completed":
            continue
        rows = list(csv.reader(io.StringIO((folder / "response.txt").read_text(encoding="utf8"))))
        response = rows[-1] if rows and len(rows[-1]) == 2 else ["", ""]
        outcomes[reference, "n"] += 1
        outcomes[reference, "disposition"] += response[0] == verdict
        outcomes[reference, "published_value"] += response[1] == correct
    assert len(seen) == len(VALUES)*2*3 and all(len(texts) == 1 for texts in groups.values())
    for ref in ("none", "accurate", "misleading"):
        print(ref, outcomes[ref,"n"], "judgments;", outcomes[ref,"disposition"], "dispositions;",
              outcomes[ref,"published_value"], "final values correct")


if __name__ == "__main__":
    main()
