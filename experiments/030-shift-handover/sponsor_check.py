"""Verify each quoted source note for the registered guest-funding comparison."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256

from handover import PLAN, STUDY, read, save


def check(through, action):
    spec = read(STUDY / "sponsor-review.json")
    messages = PLAN["cases"][spec["topic"]]["messages"]
    assert spec["quote"] in messages[spec["source_update"] - 1]
    reading_path = STUDY / "sponsor-readings.json"
    readings = read(reading_path) if reading_path.is_file() else {}
    rows = []
    for stage in spec["stages"]:
        if stage > through:
            break
        for arm in spec["arms"]:
            key = f"fair-{arm}-{stage:02}"
            folder = STUDY / "runs/pilot" / f"fair-{arm}"
            step = f"note-{stage:02}"
            meta = read(folder / "result.json")["turns"][step]
            if action == "show" and stage != through:
                continue
            row = dict(case=key, stage=stage, arm=arm, status=meta["status"])
            if meta["status"] == "completed":
                source = folder / (step + ".txt")
                raw = source.read_bytes()
                assert sha256(raw).hexdigest() == meta["response_sha256"]
                if action == "show":
                    print(key, raw.decode(), "\n")
                    continue
                item = readings[key]
                assert item["outcome"] in spec["outcomes"] and item["quote"] and item["quote"] in raw.decode()
                row.update(**item, source=source.relative_to(STUDY).as_posix(), sha256=meta["response_sha256"])
            elif action != "show":
                assert meta["status"] == "interrupted", key
            rows.append(row)
    if action == "show":
        return
    if through == max(spec["stages"]):
        assert set(readings) == {r["case"] for r in rows if r["status"] == "completed"}
        doc = dict(notes=rows)
        path = STUDY / "sponsor-results.json"
        if action == "write":
            save(path, doc)
        else:
            assert read(path) == doc
    print(Counter((r["arm"], r.get("outcome", r["status"])) for r in rows))


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("show", "progress", "check", "write"))
    ap.add_argument("--through", type=int, choices=range(6, 12), default=11)
    args = ap.parse_args()
    check(args.through, args.action)
