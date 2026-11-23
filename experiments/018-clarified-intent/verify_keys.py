"""Check the quoted evidence for each editorial reading of the twelve actual turns."""
import hashlib
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parent
if __name__ == "__main__":
    review = json.loads((STUDY/"clarification-review.json").read_text(encoding="utf8"))
    plan = json.loads((STUDY/"pilot.json").read_text(encoding="utf8"))
    assert set(review) == set(plan["cases"])
    for key, rows in review.items():
        assert set(rows) == {"draft", *plan["cases"][key]["arms"]}
        for stage, row in rows.items():
            raw = (STUDY/"runs/pilot"/key/(stage+".txt")).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == row["reply_sha256"]
            assert row["evidence"] and all(q in raw.decode("utf8") for q in row["evidence"])
            if stage != "draft":
                assert row["judgment"] == "matches_clarification"
    print("All four initial readings and eight clarified-answer evidence excerpts verified.")
