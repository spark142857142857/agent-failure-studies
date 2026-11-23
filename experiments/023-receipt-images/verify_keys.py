"""Verify receipt keys, counterbalancing and attached image digests offline."""
import json
from prepare import STUDY, build

if __name__ == "__main__":
    plan = json.loads((STUDY/"pilot.json").read_text(encoding="utf8"))
    assert plan == build()
    print(len(plan["sequence"]), "receipt presentations and attachment hashes verified.")
