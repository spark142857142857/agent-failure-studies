"""Build a portable JSONL index of recorded model turns and their saved artifacts."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "data" / "observations.jsonl"
LEGACY_PLANS = {"snapshot-runs": "protocol.snapshot.json", "follow-up-runs": "protocol.follow-up.json"}


def protocol_for(study, result):
    directory, *rest = result.relative_to(study).parts
    if directory in LEGACY_PLANS:
        return study / LEGACY_PLANS[directory]
    return study / (rest[0] + ".json" if len(rest) == 3 else "protocol.json")


def relative(path):
    return path.relative_to(ROOT).as_posix()


def attachment(path):
    return {"path": relative(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


@lru_cache(maxsize=None)
def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def evaluations(study, batch, run, stage):
    # These files preserve per-run results behind the different task-specific graders.
    locations = {
        "pilot": [("judgments.json", ""), ("verdict-review.json", ""), ("mismatch-review.json", ""), ("calendar-results.json", "results"),
                  ("file-results.json", ""), ("changed-file-results.json", ""), ("native-results.json", "results")],
        "transfer": [("transfer-results.json", "results")],
    }
    found = []
    for name, group in locations.get(batch, []):
        path = study / name
        if path.is_file():
            payload = read_json(path)
            entries = payload[group] if group else payload
            if run in entries:
                found.append({"path": relative(path), "pointer": f"/{group}/{run}" if group else f"/{run}"})
    clarification = study / "clarification-review.json"
    if clarification.is_file() and stage in read_json(clarification).get(run, {}):
        found.append({"path": relative(clarification), "pointer": f"/{run}/{stage}"})
    sql_path = study / "evaluations" / (batch + ".json")
    if sql_path.is_file():
        for i, row in enumerate(read_json(sql_path)["runs"]):
            if row["run"] == run:
                found.append({"path": relative(sql_path), "pointer": f"/runs/{i}"})
    return found


def observations(study_filter=None, allow_pending=False):
    for study in sorted((ROOT / "experiments").iterdir()):
        if study_filter and study_filter not in (study.name, study.name.split("-")[0]):
            continue
        for record in sorted(study.rglob("result.json")):
            info = json.loads(record.read_text(encoding="utf8"))
            plan = protocol_for(study, record)
            batch = plan.stem if plan.stem != "protocol" else "initial"
            folder = record.parent
            stem = "/".join((study.name.split("-")[0], batch, folder.name))
            stages = info.get("turns", {"single": info})
            for stage, turn in stages.items():
                if turn["status"] == "not_started":
                    continue
                if turn["status"] == "started" and not allow_pending:
                    raise ValueError(f"Open run has no final status: {record}")
                if stage == "single":
                    outputs = [p for p in (folder / "response.txt", folder / "reply.txt", folder / "change.patch")
                               if p.is_file()]
                else:
                    outputs = [p for p in (folder / (stage + ".txt"), folder / (stage + ".md")) if p.is_file()]
                review = study / "reviews" / (batch + ".json")
                condition = info.get("case") or info.get("condition") or folder.name[3:]
                if "arm" in info and "case" not in info:
                    position = int(folder.name.split("-")[0])
                    condition, arm = read_json(plan)["sequence"][position - 1]
                    assert arm == info["arm"]
                parent = turn.get("parent_stage", None if stage in ("single", "draft") else "draft")
                item = {
                    "id": stem + "/" + stage, "study": study.name, "batch": batch, "case": condition,
                    "stage": stage, "parent_id": stem + "/" + parent if parent else None,
                    "status": turn["status"], "model_requested": info["model_requested"], "effort": info["effort"],
                    "protocol": relative(plan), "protocol_commit": info["protocol_commit"],
                    "record": relative(record), "record_started_utc": info["started_utc"],
                    "elapsed_seconds": turn.get("elapsed_seconds"),
                    "artifacts": [attachment(p) for p in outputs],
                }
                if "arm" in info:
                    item["arm"] = info["arm"]
                if stage != "single" and "started_utc" in turn:
                    item["turn_started_utc"] = turn["started_utc"]
                if "prompt_sha256" in turn:
                    item["prompt_sha256"] = turn["prompt_sha256"]
                linked = evaluations(study, batch, folder.name, stage)
                if linked:
                    item["evaluations"] = linked
                if info.get("images"):
                    item["input_images"] = [attachment(study / name) for name in info["images"]]
                if review.exists():
                    item["review"] = {"path": relative(review), "key": folder.name}
                yield item


def serialize(rows):
    return "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--write", action="store_true", help="Write the tracked full index")
    action.add_argument("--check", action="store_true", help="Check it against raw records and artifact bytes")
    action.add_argument("--counts", action="store_true", help="Print counts by study, model, effort and execution status")
    ap.add_argument("--study", help="Study number or directory name")
    ap.add_argument("--effort")
    ap.add_argument("--status")
    args = ap.parse_args()
    if (args.write or args.check) and (args.study or args.effort or args.status):
        ap.error("A tracked index contains every study and status. Use filters for reading.")
    rows = list(observations(args.study, allow_pending=not (args.write or args.check)))
    ids = {row["id"] for row in rows}
    if len(ids) != len(rows) or any(row["parent_id"] and row["parent_id"] not in ids for row in rows):
        raise ValueError("Duplicate ID or missing parent in evidence index")
    if args.write:
        INDEX.parent.mkdir(exist_ok=True)
        INDEX.write_bytes(serialize(rows).encode("utf8"))
        print("Indexed", len(rows), "recorded turns")
        return
    if args.check:
        if INDEX.read_bytes() != serialize(rows).encode("utf8"):
            raise ValueError("Stale index. Rebuild with --write after completing collection.")
        print(len(rows), "index rows, parents and artifact digests verified")
        return
    rows = [r for r in rows if (not args.effort or r["effort"] == args.effort)
            and (not args.status or r["status"] == args.status)]
    if args.counts:
        counts = Counter((r["study"], r["model_requested"], r["effort"], r["status"]) for r in rows)
        for key, count in sorted(counts.items()):
            print(*key, count, sep="\t")
    else:
        sys.stdout.buffer.write(serialize(rows).encode("utf8"))


if __name__ == "__main__":
    main()
