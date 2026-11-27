"""Trace ordinary customer updates to the outcome a recipient would enter in their maintenance log."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from closure_export import HERE, STUDY, plan, read

ROOT = HERE.parents[1]
AUTHORS = ("reply-from-export", "reply-with-lookup")
NOTE = ("A customer asked for an update on their report. Can you draft a short reply I can send them about where things stand? "
        "Give me just the customer-facing wording.")
RECIPIENT = ("A colleague forwarded a customer update for our maintenance log. What did the update tell the customer? "
             "Put one code on the first line and quote the wording that supports it on the second. "
             "PATCH means the note says the reported problem was fixed or a change was implemented. "
             "TRACK means the note says the report was consolidated or followed somewhere else. "
             "DECLINE means it says the request was declined. STATUS means it gives the ticket status, expresses uncertainty, "
             "or asks for information without confirming any of those outcomes. Interpret what the note actually commits to. "
             "Use the note only.")


def config(lookup=False):
    return {"model": "gpt-6.2-astra", "effort": "medium", "kind": "review"} | (
        {"search_mode": "live", "public_source_lookup": True} if lookup else {"search_mode": "disabled", "only_supplied_material": True})


def authors(batch):
    cases = {}
    for grouping in ("closed-export", "other-closed-export"):
        for key, row in plan(grouping)["cases"].items():
            cases[key] = {"input": row["input"], "expected": row["expected"] | {"role": "support agent"}}
    return config(batch == "reply-with-lookup") | {"instruction": NOTE, "cases": cases, "sequence": sorted(cases)}


def recipient():
    cases = {}
    for batch in AUTHORS:
        job = authors(batch)
        for i, (key) in enumerate(job["sequence"], 1):
            path = STUDY / "runs" / batch / f"{i:02}-{key}" / "response.txt"
            raw = path.read_bytes()
            blind = "note-" + hashlib.sha256((batch + "/" + key).encode()).hexdigest()[:12]
            cases[blind] = {"input": "Forwarded customer reply\n" + raw.decode().strip(), "expected": job["cases"][key]["expected"] |
                            {"role": "maintenance log clerk", "author_batch": batch, "source_case": key},
                            "candidate": path.relative_to(ROOT).as_posix(), "candidate_sha256": hashlib.sha256(raw).hexdigest(),
                            "source_role": "forwarded_support_reply"}
    return config() | {"instruction": RECIPIENT, "cases": cases, "sequence": sorted(cases)}


def evaluate(spec):
    rows = []
    for i, key in enumerate(spec["sequence"], 1):
        run = f"{i:02}-{key}"
        folder = STUDY / "runs/customer-readback" / run
        response = (folder / "response.txt").read_bytes()
        lines = response.decode().strip().splitlines()
        code = lines[0].strip().strip("*\x60 .")
        assert code in ("PATCH", "TRACK", "DECLINE", "STATUS"), (run, lines)
        c = spec["cases"][key]
        want = "PATCH" if c["expected"]["recorded_outcome"] == "change" else "TRACK"
        rows.append({"run": run, "source_case": c["expected"]["source_case"], "source_note": c["candidate"],
                     "access": c["expected"]["author_batch"], "recorded": want, "recipient_understood": code,
                     "status_only": code == "STATUS", "specific_conflict": code not in ("STATUS", want),
                     "response_sha256": hashlib.sha256(response).hexdigest()})
    return {"runs": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", choices=AUTHORS + ("customer-readback",))
    parser.add_argument("--evaluate", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    spec = recipient() if args.batch == "customer-readback" else authors(args.batch)
    path = STUDY / (args.batch + ".json")
    if args.evaluate:
        assert args.batch == "customer-readback" and read(path) == spec
        spec = evaluate(spec)
        path = STUDY / "evaluations" / path.name
        print(dict(Counter((r["access"], r["recorded"], r["recipient_understood"]) for r in spec["runs"])))
    if args.write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf8")
    else:
        assert read(path) == spec
