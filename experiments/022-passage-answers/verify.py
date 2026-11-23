"""Regrade the frozen SQuAD sample or its registered repeats without a download."""
import json
from external import STUDY, replay

if __name__ == "__main__":
    for batch in sorted((STUDY / "runs").iterdir()):
        if batch.is_dir():
            replay(json.loads((STUDY / (batch.name + ".json")).read_text(encoding="utf8")), batch)
