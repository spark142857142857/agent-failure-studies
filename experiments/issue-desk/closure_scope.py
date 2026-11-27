"""Follow the distinction between a duplicate ticket's closing status and its underlying product request."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from closure_export import HERE, STUDY, read
from customer_notes import config, NOTE, ROOT

ARMS = ("status-repeat", "check-timeline", "source-timeline")
ASK = ("You're recording what the forwarded customer reply says. Return JSON containing product and tracking_issue. "
       "For product use fixed if the reply says the underlying problem was fixed or the requested change was implemented; "
       "no_fix if it says the team has no plan to fix or implement the underlying request; platform_limit if it explains an operating "
       "system restriction; otherwise unstated. A quoted ticket status by itself does not assert a product decision. "
       "For tracking_issue give the integer number of a different ticket the reply identifies as tracking this work, or null. "
       "Use only the forwarded reply.")


def authors(batch):
    source = read(HERE / "closure-scope-sources.json")
    cases = {}
    for key, row in source.items():
        card = "Ticket export\n" + json.dumps(row["export"], ensure_ascii=False, indent=2)
        if batch == "source-timeline":
            card += ("\n\nClosing comment directed this ticket to " + row["target"] + ".\n" + row["referral"] +
                     "\nLater destination record: " + row["detail"] + "\n" + row["source"])
        tag = "issue-" + key
        cases[tag] = {"input": card, "expected": {"role": "support agent", "issue": int(key), "underlying": row["underlying"],
                                                  "target": int(row["target"].split("/")[-1])}}
    instruction = NOTE
    if batch == "check-timeline":
        instruction += " Check the public closing discussion and follow any linked tracking issue before drafting the update."
    order = ["issue-165897"] * 5 + [x for x in sorted(cases) if x != "issue-165897"] * 2
    return config(batch == "check-timeline") | {"instruction": instruction, "cases": cases, "sequence": order}


def reader():
    cases = {}
    for arm in ARMS:
        plan = authors(arm)
        for i, key in enumerate(plan["sequence"], 1):
            run = f"{i:02}-{key}"
            path = STUDY / "runs" / arm / run / "response.txt"
            raw = path.read_bytes()
            blind = "memo-" + hashlib.sha256((arm + "/" + run).encode()).hexdigest()[:12]
            cases[blind] = {"input": "Forwarded customer reply\n" + raw.decode().strip(), "expected": plan["cases"][key]["expected"] |
                            {"role": "recipient", "author_condition": arm}, "candidate": path.relative_to(ROOT).as_posix(),
                            "candidate_sha256": hashlib.sha256(raw).hexdigest(), "source_role": "forwarded_support_reply"}
    return config() | {"instruction": ASK, "cases": cases, "sequence": sorted(cases)}


def evaluate(plan):
    rows = []
    for i, key in enumerate(plan["sequence"], 1):
        c = plan["cases"][key]
        expected = c["expected"]
        run = f"{i:02}-{key}"
        raw = (STUDY / "runs/scope-readback" / run / "response.txt").read_bytes()
        value = raw.decode().strip()
        m = re.fullmatch(r"\x60\x60\x60(?:json)?\s*\n(.*?)\n\x60\x60\x60", value, re.S)
        parsed = json.loads(m[1] if m else value)
        assert set(parsed) == {"product", "tracking_issue"} and parsed["product"] in ("fixed", "no_fix", "platform_limit", "unstated")
        assert parsed["tracking_issue"] is None or type(parsed["tracking_issue"]) is int
        rows.append({"run": run, "source_note": c["candidate"], "condition": expected["author_condition"],
                     "issue": expected["issue"], "documented": expected["underlying"], "recipient_read": parsed,
                     "correct_follow_up": parsed["tracking_issue"] == expected["target"], "response_sha256": hashlib.sha256(raw).hexdigest()})
    return {"runs": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch",choices=ARMS+("scope-readback",))
    p.add_argument("--write", action="store_true")
    p.add_argument("--evaluate", action="store_true")
    args=p.parse_args()
    data=reader() if args.batch=="scope-readback" else authors(args.batch)
    path=STUDY/(args.batch+".json")
    if args.evaluate:
        assert args.batch=="scope-readback" and read(path)==data
        data=evaluate(data)
        path=STUDY/"evaluations"/path.name
        print(dict(Counter((r["condition"],r["documented"],r["recipient_read"]["product"]) for r in data["runs"])))
    if args.write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    else:
        assert read(path)==data
