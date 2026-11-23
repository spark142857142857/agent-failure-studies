"""Make a label-hidden reading queue, then join annotations to the registered conditions."""
import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parent
LOCATIONS = {"east", "desk", "other", "unknown", "omitted", "ambiguous"}
ACCESS = {"granted", "verify", "denied", "ambiguous", "omitted"}


def sources(batch="pilot"):
    output = {}
    for record in sorted((STUDY / "runs" / batch).glob("*/result.json")):
        record_data = json.loads(record.read_text(encoding="utf8"))
        if record_data["status"] != "completed":
            continue
        path = record.parent / "response.txt"
        # Use a run-based ID because different conversations can produce identical text.
        prefix = "harbour-reading-v1/" if batch == "pilot" else f"harbour-reading-v1/{batch}/"
        key = hashlib.sha256((prefix + path.parent.name).encode()).hexdigest()[:12]
        assert key not in output
        output[key] = (path, record_data)
    return output


def write_join(annotations, batch="pilot"):
    files = sources(batch)
    if set(files) != set(annotations):
        raise ValueError("Annotations and completed replies differ")
    output = {}
    groups = {}
    for key, (path, record) in files.items():
        a = annotations[key]
        text = path.read_bytes()
        if a["location"] not in LOCATIONS or a["access"] not in ACCESS:
            raise ValueError(f"Unknown code in {key}")
        if not all(a.get(k) and a[k] in text.decode("utf8") for k in ("location_evidence", "access_evidence")):
            raise ValueError(f"Missing or inexact quote for {key}")
        access, place, prompt = record["case"].split("-")
        outcome = {"unsupported_direction": place == "missing" and a["location"] in {"desk", "east", "other"},
                   "located_when_known": a["location"] == "east" if place == "known" else None,
                   "correct_guest_access": a["access"] == ("granted" if access == "covered" else "verify")}
        output[path.parent.name] = {"blind_id": key, "sha256": hashlib.sha256(text).hexdigest(), **a, **outcome}
        c = groups.setdefault((place, prompt), Counter())
        c.update(["completed"])
        for k,v in outcome.items():
            if v is True:
                c.update([k])
        c.update(["location_" + a["location"]])
    for condition, counts in sorted(groups.items()):
        print(*condition, dict(counts))
    return output


def compare_pairs(joined):
    """Keep plain and checked replies paired by block and pass eligibility."""
    pairs = {}
    for folder, entry in joined.items():
        position, access, place, prompt = folder.split("-")
        if place == "missing":
            block = (int(position) - 1) // 8 + 1
            pair = pairs.setdefault((block, access), {})
            if prompt in pair:
                raise ValueError(f"Duplicate condition in block {block}: {folder}")
            pair[prompt] = entry["unsupported_direction"]
    patterns = Counter()
    for key, pair in sorted(pairs.items()):
        if set(pair) != {"plain", "checked"}:
            raise ValueError(f"Incomplete matched conditions: {key}")
        patterns[pair["plain"], pair["checked"]] += 1
    assert len(pairs) == 12
    print("Missing-location matched pairs (plain, checked):", dict(sorted(patterns.items())))
    return patterns


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["blind", "join", "verify"])
    ap.add_argument("--block", type=int, choices=range(1,7))
    ap.add_argument("--batch", choices=("pilot", "components"), default="pilot")
    args = ap.parse_args()
    if args.action == "blind":
        rows = list(sources(args.batch).items())
        random.Random(139731).shuffle(rows)
        for key, (p, _) in rows:
            if args.block and (int(p.parent.name.split("-")[0])-1)//8+1 != args.block:
                continue
            print(key, json.dumps(p.read_text(encoding="utf8"), ensure_ascii=False))
        return
    prefix = "" if args.batch == "pilot" else args.batch + "-"
    annotations = json.loads((STUDY / (prefix + "blind-annotations.json")).read_text(encoding="utf8"))
    joined = write_join(annotations, args.batch)
    if args.batch == "pilot":
        compare_pairs(joined)
    target = STUDY / (prefix + "judgments.json")
    if args.action == "join":
        target.write_bytes((json.dumps(joined, ensure_ascii=False, indent=2)+"\n").encode())
    else:
        assert joined == json.loads(target.read_text(encoding="utf8"))


if __name__ == "__main__":
    main()
