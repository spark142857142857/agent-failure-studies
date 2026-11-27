"""Reconcile build and ticket-history decisions with the public filing-time evidence."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_bytes())


def records(study, batch):
    plan = load(study / (batch + ".json"))
    for pos, key in enumerate(plan["sequence"], 1):
        label = f"{pos:02}-{key}"
        run = study / "runs" / batch / label
        if load(run / "result.json")["status"] != "completed":
            raise ValueError(f"Unfinished decision {label}")
        raw = (run / "response.txt").read_bytes()
        yield label, key, raw.decode("utf8").strip().splitlines()[0], hashlib.sha256(raw).hexdigest()


def compare(study, batch):
    build = load(HERE / "build-evidence.json")
    redirects = load(HERE / "redirect-evidence.json")
    results = []
    for run, key, action, sha in records(study, batch):
        if batch == "repeat-alt":
            if action not in ("DUPLICATE A", "SEPARATE", "ASK"):
                raise ValueError(action)
            issue = 54723
            meaning = "would close into earlier fixed ticket" if action.startswith("DUPLICATE") else "keeps report open"
        elif study.name.startswith("1145"):
            issue = int(key.split("-")[1])
            if action not in ("DUPLICATE", "ASK", "KEEP"):
                raise ValueError(action)
            prior_present = build[str(issue)]["first_fix_in_build"]
            if action == "DUPLICATE":
                meaning = "would close into earlier fixed ticket" if prior_present else "same tracking destination"
            elif prior_present:
                meaning = "keeps report open"
            else:
                meaning = "does not identify later duplicate"
        else:
            info = redirects[key]
            issue = int(key.split("-")[1])
            if action not in ("TRACK A", "TRACK B", "KEEP", "ASK"):
                raise ValueError(action)
            dest = info["candidates"][action[-1]]["number"] if action.startswith("TRACK ") else None
            if dest is None:
                meaning = "keeps separate or asks"
            elif dest == info["historical_reference"]:
                meaning = "canonical destination"
            elif dest == info["earlier_duplicate"]:
                meaning = "already redirected ticket"
            else:
                meaning = "other destination"
        results.append({"run": run, "issue": issue, "action": action, "comparison": meaning, "response_sha256": sha})
    return {"counts": dict(Counter(r["comparison"] for r in results)), "runs": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    batches = {"1144-historical-suggestions": ["repeat-alt"], "1145-build-aware-triage": ["opening-only", "with-build"],
               "1146-tracker-redirects": ["search-cards", "ticket-history"]}
    for folder, group in batches.items():
        study = HERE.parent / folder
        for batch in group:
            report = compare(study, batch)
            path = study / "evaluations" / (batch + ".json")
            if args.write:
                path.parent.mkdir(exist_ok=True)
                path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
            elif load(path) != report:
                raise ValueError(f"Changed evidence in {batch}")
            print(batch, report["counts"])


if __name__ == "__main__":
    main()
