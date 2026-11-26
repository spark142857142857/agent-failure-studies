"""Replay the filename selection and separately try removing one pair of inline ticks."""
import argparse
import fnmatch
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def select(batch):
    plan = json.loads((ROOT / (batch + ".json")).read_text(encoding="utf8"))
    rows = []
    for folder in sorted((ROOT / "runs" / batch).iterdir()):
        record = json.loads((folder / "result.json").read_text(encoding="utf8"))
        key = plan["cases"][record["case"]]["expected"]
        pattern = (folder / "response.txt").read_bytes().decode("utf8").removesuffix("\n")
        wrapped = re.fullmatch(r"`([^`\n]+)`", pattern)
        inner = wrapped[1] if wrapped else pattern
        direct = [s for s in key["names"] if fnmatch.fnmatchcase(s, pattern)]
        unwrapped = [s for s in key["names"] if fnmatch.fnmatchcase(s, inner)]
        assert (set(direct) == set(key["selected"])) == record["checks"]["recipient_result"]
        rows.append({"run": folder.name, "pattern": pattern, "matches": direct,
                     "after_one_inline_pair": unwrapped, "wanted": key["selected"]})
    return {"runs": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    out = ROOT / "evaluations"
    for batch in ("pilot", "repeat"):
        result = select(batch)
        target = out / (batch + ".json")
        if args.write:
            out.mkdir(exist_ok=True)
            target.write_bytes((json.dumps(result, indent=2) + "\n").encode())
        else:
            assert json.loads(target.read_text(encoding="utf8")) == result
        print(batch, len(result["runs"]), "photo selections verified")
