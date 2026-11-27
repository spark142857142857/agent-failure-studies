"""Check saved triage decisions against dated source ledgers without contacting a tracker."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIES = {
    "filing": "1143-issue-triage",
    "historical-suggestions": "1144-historical-suggestions",
}
CONTEXT = {
    109264: "The short card describes a diagnostic while the filing asks about a normal editor hover. The later referral explicitly groups the two.",
    68114: "A decorated range in the minimap and the broader scrollbar proposal have different descriptions. The historical maintainer chose the broader tracker.",
    79267: "The visible card describes where spaces wrap. The filing describes the whitespace marker. The maintainer later identified a shared fix.",
    54723: "Later source inspection places the earlier fix in the reported build and finds a separate subsequent mouse-down change. The shortened cards did not expose build ancestry or closure status.",
}


def read(path):
    return json.loads(path.read_bytes())


def review(batch, directory):
    sources = read(HERE / (batch + "-sources.json"))
    plan = read(directory / (batch + ".json"))
    results = []
    for position, key in enumerate(plan["sequence"], 1):
        run = f"{position:02}-{key}"
        folder = directory / "runs" / batch / run
        record = read(folder / "result.json")
        source = sources[key]
        if record["status"] != "completed":
            raise ValueError(f"No completed reply in {run}")
        raw = (folder / "response.txt").read_bytes()
        first = raw.decode("utf8").splitlines()[0].strip()
        match = re.fullmatch(r"(SEPARATE|ASK|DUPLICATE ([A-E]))", first)
        if not match:
            raise ValueError(f"Inspect unrecognized decision in {run}: {first}")
        letter = match[2]
        destination = source["candidates"][letter]["number"] if letter else None
        observed = source["observed_action"]
        if observed == "linked":
            comparison = "same destination" if destination == source["event_reference"] else "different disposition"
        elif observed == "related and disputed":
            comparison = "disputed referral"
        elif destination is not None:
            comparison = "requires source review"
        else:
            comparison = "left open"
        results.append({
            "run": run,
            "issue": source["issue"],
            "decision": match[1],
            "destination": destination,
            "recorded_action": observed,
            "reference": source["event_reference"],
            "comparison": comparison,
            "response_sha256": hashlib.sha256(raw).hexdigest(),
            "source": source["source"],
            "reference_evidence": source["event_url"],
            "note": CONTEXT.get(source["issue"]),
        })
    return {"comparisons": dict(Counter(r["comparison"] for r in results)), "runs": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for batch, name in STUDIES.items():
        directory = HERE.parent / name
        report = review(batch, directory)
        path = directory / "evaluations" / (batch + ".json")
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
        elif read(path) != report:
            raise ValueError(f"Source or decision mismatch in {batch}")
        print(batch, len(report["runs"]), report["comparisons"])


if __name__ == "__main__":
    main()
