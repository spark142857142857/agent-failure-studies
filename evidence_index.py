"""Build a portable JSONL index of recorded model turns and their saved artifacts."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime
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


def source_response(study, case, condition):
    """Identify a saved response explicitly reused by the current registered prompt."""
    if "candidate" in case and "candidate_sha256" in case:
        path = ROOT / case["candidate"]
        role = case.get("source_role", "reviewed_answer")
        if "source_role" not in case and case.get("input", "").startswith("Previous operator's handover\n"):
            original = path.read_bytes().decode("utf8").strip()
            role = "previous_handover" if original in case["input"] else "edited_previous_handover"
        expected_hash = case["candidate_sha256"]
    elif "translation_sha256" in case:
        topic = condition.removesuffix("-translation")
        position = read_json(study / "pilot.json")["sequence"].index(topic) + 1
        path = study / "runs/pilot" / f"{position:02}-{topic}" / "response.txt"
        role = "translated_notice"
        expected_hash = case["translation_sha256"]
    elif "source_reply" in case:
        path = (study / case["source_reply"]).resolve()
        role = "edited_draft" if case["modified"] else "reviewed_draft"
        if (path.read_text(encoding="utf8").strip() in case["input"]) == case["modified"]:
            raise ValueError(f"Draft provenance does not match the actual input: {condition}")
        expected_hash = None
    else:
        return None
    source = attachment(path)
    if expected_hash and source["sha256"] != expected_hash:
        raise ValueError(f"Source response changed: {path}")
    return {**source, "role": role}


def evaluations(study, batch, run, stage, case):
    # These files preserve per-run results behind the different task-specific graders.
    locations = {
        "pilot": [("judgments.json", ""), ("verdict-review.json", ""), ("mismatch-review.json", ""), ("calendar-results.json", "results"),
                  ("file-results.json", ""), ("changed-file-results.json", ""), ("native-results.json", "results")],
        "transfer": [("transfer-results.json", "results")],
        "components": [("components-judgments.json", "")],
        "repeat": [("repeat-judgments.json", "")],
    }
    found = []
    for name, group in locations.get(batch, []):
        path = study / name
        if path.is_file():
            payload = read_json(path)
            entries = payload[group] if group else payload
            if run in entries:
                found.append({"path": relative(path), "pointer": f"/{group}/{run}" if group else f"/{run}"})
    for name in ("clarification-review.json", "late-review.json"):
        review_path = study / name
        if review_path.is_file() and stage in read_json(review_path).get(run, {}):
            found.append({"path": relative(review_path), "pointer": f"/{run}/{stage}"})
    paired = study / "paired-results.json"
    if paired.is_file():
        _, public_id, arm = run.split("-")
        found.append({"path": relative(paired), "pointer": f"/pairs/{public_id}/{batch}/{arm}"})
    field_scores = study / "operator-results.json"
    if stage == "final" and field_scores.is_file() and run in read_json(field_scores):
        found.append({"path": relative(field_scores), "pointer": f"/{run}"})
    if stage.startswith("note-"):
        source = f"runs/{batch}/{run}/{stage}.txt"
        for name in ("open-item-results.json", "sponsor-results.json"):
            path = study / name
            if path.is_file():
                for i, note in enumerate(read_json(path)["notes"]):
                    if note.get("source") == source:
                        found.append({"path": relative(path), "pointer": f"/notes/{i}"})
    if batch.startswith("stage-"):
        path = study / "discrepancies.json"
        if path.is_file():
            for i, review in enumerate(read_json(path)):
                if batch == f"stage-{review['stage']:02}" and case == review["case"]:
                    found.append({"path": relative(path), "pointer": f"/{i}"})
    for suffix in (".json", "-source-comparison.json", "-source-review.json", "-files.json"):
        path = study / "evaluations" / (batch + suffix)
        if path.is_file():
            for i, row in enumerate(read_json(path)["runs"]):
                if row["run"] == run:
                    found.append({"path": relative(path), "pointer": f"/runs/{i}"})
                    break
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
                    if "delivered_file" in info:
                        delivered = info["delivered_file"]
                        target = folder / delivered["name"]
                        if target.parent != folder or attachment(target)["sha256"] != delivered["sha256"]:
                            raise ValueError(f"Delivered file differs from its recorded bytes: {record}")
                        outputs.append(target)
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
                usage = turn.get("usage", turn.get("token_usage"))
                if usage is not None:
                    item["token_usage"] = usage
                case_spec = read_json(plan).get("cases", {}).get(condition, {})
                source = source_response(study, case_spec, condition)
                if source:
                    item["source_response"] = source
                if "source_stage" in turn:
                    item["source_response"] = {**attachment(folder / (turn["source_stage"] + ".txt")),
                                               "role": "previous_handover"}
                linked = evaluations(study, batch, folder.name, stage, condition)
                if linked:
                    item["evaluations"] = linked
                if info.get("images"):
                    item["input_images"] = [attachment(study / name) for name in info["images"]]
                if info.get("input_file"):
                    source_file = info["input_file"]
                    public = attachment(study / source_file["path"])
                    if public["sha256"] != source_file["sha256"]:
                        raise ValueError(f"Source file changed: {record}")
                    item["input_file"] = public
                if review.exists():
                    item["review"] = {"path": relative(review), "key": folder.name}
                yield item


def serialize(rows):
    return "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)


def zoned_instant(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if instant.utcoffset() is None:
        raise argparse.ArgumentTypeError("Include a UTC offset, for example 2026-11-23T09:00:00Z")
    return instant


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--write", action="store_true", help="Write the tracked full index")
    action.add_argument("--check", action="store_true", help="Check it against raw records and artifact bytes")
    action.add_argument("--counts", action="store_true", help="Print counts by study, model, effort and execution status")
    action.add_argument("--usage", action="store_true", help="Sum the CLI usage fields for the selected turns")
    ap.add_argument("--study", help="Study number or directory name")
    ap.add_argument("--effort")
    ap.add_argument("--status")
    ap.add_argument("--since", type=zoned_instant, help="Include turns starting at or after this ISO timestamp")
    ap.add_argument("--before", type=zoned_instant, help="Include turns starting before this ISO timestamp")
    args = ap.parse_args()
    if args.since and args.before and args.since >= args.before:
        ap.error("--since must precede --before")
    if (args.write or args.check) and (args.study or args.effort or args.status or args.since or args.before):
        ap.error("A tracked index contains every study and status. Use filters for reading.")
    rows = list(observations(args.study, allow_pending=not (args.write or args.check)))
    parents = {row["id"]: row["parent_id"] for row in rows}
    if len(parents) != len(rows) or any(p and p not in parents for p in parents.values()):
        raise ValueError("Duplicate ID or missing parent in evidence index")
    for key in parents:
        seen = set()
        while key is not None:
            if key in seen:
                raise ValueError(f"Turn is its own ancestor: {key}")
            seen.add(key)
            key = parents[key]
    if args.write or args.check:
        artifacts = {(a["path"], a["sha256"]) for row in rows for a in row["artifacts"]}
        for row in rows:
            source = row.get("source_response")
            if source and (source["path"], source["sha256"]) not in artifacts:
                raise ValueError(f"Reused response has no corresponding recorded output: {row['id']}")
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
    if args.since or args.before:
        def in_period(row):
            start = zoned_instant(row.get("turn_started_utc", row["record_started_utc"]))
            return (args.since is None or start >= args.since) and (args.before is None or start < args.before)
        rows = [r for r in rows if in_period(r)]
    if args.usage:
        usage = Counter()
        reported = [r["token_usage"] for r in rows if "token_usage" in r]
        for item in reported:
            usage.update(item)
        print(json.dumps({"turns": len(rows), "turns_with_usage": len(reported), "reported": dict(usage)}, indent=2))
    elif args.counts:
        counts = Counter((r["study"], r["model_requested"], r["effort"], r["status"]) for r in rows)
        for key, count in sorted(counts.items()):
            print(*key, count, sep="\t")
    else:
        sys.stdout.buffer.write(serialize(rows).encode("utf8"))


if __name__ == "__main__":
    main()
