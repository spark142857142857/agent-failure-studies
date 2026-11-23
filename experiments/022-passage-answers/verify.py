"""Regrade the frozen SQuAD sample or its registered repeats without a download."""
import json
from external import STUDY, replay

if __name__ == "__main__":
    for batch in sorted((STUDY / "runs").iterdir()):
        if batch.is_dir():
            replay(json.loads((STUDY / (batch.name + ".json")).read_text(encoding="utf8")), batch)
    reviewed = json.loads((STUDY/"mismatch-review.json").read_text(encoding="utf8"))
    misses = {}
    for path in sorted((STUDY/"runs/pilot").glob("*/result.json")):
        record = json.loads(path.read_text(encoding="utf8"))
        if record["status"] == "completed" and not record["checks"]["normalized_exact"]:
            misses[path.parent.name] = record["response_sha256"]
    assert {key: row["response_sha256"] for key,row in reviewed.items()} == misses
    print(len(misses), "exact-match disagreements have linked editorial judgments")
