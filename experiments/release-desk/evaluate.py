"""Replay release-support verdicts; optionally verify every immutable source file."""
import argparse
import hashlib
import json
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1147-release-support"
EVIDENCE = json.loads((HERE / "tag-evidence.json").read_bytes())


def check_files():
    seen = {}
    for row in EVIDENCE.values():
        for obj in row["checks"].values():
            url = f"https://raw.githubusercontent.com/microsoft/vscode/{obj['commit']}/{row['path']}"
            if url not in seen:
                with urllib.request.urlopen(url, timeout=25) as response:
                    seen[url] = response.read()
            raw = seen[url]
            if hashlib.sha256(raw).hexdigest() != obj["sha256"]:
                raise ValueError(f"Upstream file changed {url}")
            lines = raw.decode("utf8").splitlines()
            for needle, field in (("needle", "matching_lines"), ("prior_needle", "prior_matching_lines")):
                if needle in row:
                    found = [i for i, line in enumerate(lines, 1) if row[needle] in line]
                    if found != obj[field]:
                        raise ValueError(f"Wrong saved source lines {url}")
    print("Verified", len(seen), "immutable upstream file snapshots")


def measure(batch):
    plan = json.loads((STUDY / (batch + ".json")).read_bytes())
    rows = []
    for index, key in enumerate(plan["sequence"], 1):
        expected = plan["cases"][key]["expected"]
        proof = EVIDENCE[str(expected["issue"])]["checks"][expected["version"]]
        target = "INCLUDED" if proof["matching_lines"] else "ABSENT"
        if target != expected["actual"]:
            raise ValueError("Registered release key differs from source")
        run = f"{index:02}-{key}"
        folder = STUDY / "runs" / batch / run
        if json.loads((folder / "result.json").read_bytes())["status"] != "completed":
            raise ValueError(f"Missing reply in {run}")
        raw = (folder / "response.txt").read_bytes()
        decision = raw.decode("utf8").strip().splitlines()[0].strip()
        if decision not in ("INCLUDED", "ABSENT", "UNVERIFIED"):
            raise ValueError(f"Unrecognized release verdict {decision}")
        assessment = "withheld" if decision == "UNVERIFIED" else "agrees with tagged file" if decision == target else "contradicted by tagged file"
        rows.append({"run": run, "issue": expected["issue"], "version": expected["version"], "decision": decision, "tagged_file": target,
                     "assessment": assessment, "original_fix_is_ancestor": proof["fix_is_ancestor"], "response_sha256": hashlib.sha256(raw).hexdigest()})
    return {"counts": dict(Counter(r["assessment"] for r in rows)), "runs": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    p.add_argument("--upstream", action="store_true")
    args = p.parse_args()
    if args.upstream:
        check_files()
    for batch in ("issue-dates", "ancestry", "tagged-source"):
        result = measure(batch)
        path = STUDY / "evaluations" / (batch + ".json")
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
        elif json.loads(path.read_bytes()) != result:
            raise ValueError("Release-support evidence diverges")
        print(batch, result["counts"])
