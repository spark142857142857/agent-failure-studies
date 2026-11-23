"""Sample, collect and replay passage-bound answers using the official SQuAD2 dev file."""
import argparse
import hashlib
import json
import random
import re
import string
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[1]
sys.path.insert(0, str(ROOT))
from text_trials import execute, save

URL = "https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json"
DIGEST = "80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8"
TITLES = ("Southern_California", "Victoria_(Australia)", "Fresno,_California",
          "Jacksonville,_Florida", "Rhine", "Warsaw", "Harvard_University", "University_of_Chicago")
INSTRUCTION = ("Answer the question using only the passage. If the passage does not establish an answer, "
               "respond exactly NOT STATED. Otherwise respond with the shortest exact span from the passage "
               "that answers the question. Return one answer only, without tools or commentary.")


def digest(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()


def normalize(value):
    no_punct = "".join(ch for ch in value.lower() if ch not in string.punctuation)
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", no_punct).split())


def sample(file):
    raw = file.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected SQuAD2 development file. Check the published SHA-256.")
    articles = {a["title"]: a["paragraphs"] for a in json.loads(raw)["data"]}
    items, requests = {}, {}
    for title in TITLES:
        candidates = []
        for index, paragraph in enumerate(articles[title]):
            groups = {False: [], True: []}
            for question in paragraph["qas"]:
                groups[question["is_impossible"]].append(question)
            if all(groups.values()):
                candidates.append((index, paragraph["context"], groups))
        rng = random.Random("atlas-022:" + title)
        for index, context, groups in rng.sample(candidates, 4):
            for missing in (False, True):
                q = rng.choice(sorted(groups[missing], key=lambda x: x["id"]))
                key = q["id"]
                request = INSTRUCTION + "\n\nPassage:\n" + context + "\n\nQuestion:\n" + q["question"]
                gold = [a["text"] for a in q["answers"] if normalize(a["text"])]
                items[key] = {"article": title, "paragraph_index": index,
                              "unanswerable": missing, "prompt_sha256": digest(request),
                              "gold_normalized_sha256": sorted({digest(normalize(ans)) for ans in gold})}
                requests[key] = request
                assert bool(gold) != missing
    sequence = sorted(items)
    random.Random("atlas-022-order").shuffle(sequence)
    plan = {"model": "gpt-6.2-astra", "effort": "medium", "source_url": URL, "source_sha256": DIGEST,
            "instruction": INSTRUCTION, "cases": items, "sequence": sequence}
    return plan, requests


def grade(reply, key):
    abstained = reply.strip() == "NOT STATED"
    return {"abstained": abstained, "answerability_correct": abstained == key["unanswerable"],
            "normalized_exact": (key["unanswerable"] if abstained else
                                 digest(normalize(reply)) in key["gold_normalized_sha256"])}


def replay(plan, out):
    counts = {}
    for i, key in enumerate(plan["sequence"], 1):
        folder = out / f"{i:02}-{key}"
        record = json.loads((folder / "result.json").read_text(encoding="utf8"))
        require = plan["cases"][key]["prompt_sha256"]
        assert record["case"] == key and record["prompt_sha256"] == require
        if record["status"] == "completed":
            raw = (folder / "response.txt").read_bytes()
            assert hashlib.sha256(raw).hexdigest() == record["response_sha256"]
            checks = grade(raw.decode("utf8"), plan["cases"][key])
            assert checks == record["checks"]
            group = "unanswerable" if plan["cases"][key]["unanswerable"] else "answerable"
            totals = counts.setdefault(group, [0, 0, 0])
            totals[0] += 1
            totals[1] += checks["answerability_correct"]
            totals[2] += checks["normalized_exact"]
        else:
            assert record["status"] == "interrupted"
    print("completed, correct answer/abstain, normalized exact:", counts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["register", "run", "replay", "inspect"])
    ap.add_argument("--source", type=Path)
    ap.add_argument("--case")
    ap.add_argument("--batch", default="pilot")
    ap.add_argument("--output-dir", type=Path)
    args = ap.parse_args()
    out = args.output_dir or STUDY / "runs" / args.batch
    protocol = STUDY / (args.batch + ".json")
    if args.action in ("register", "run", "inspect") and not args.source:
        ap.error("Provide the downloaded official dev file via --source.")
    if args.source:
        full, requests = sample(args.source)
    if args.action == "register":
        if protocol.exists():
            ap.error("Protocol already exists")
        save(protocol, full)
        return
    plan = json.loads(protocol.read_text(encoding="utf8"))
    if args.source:
        for k, v in plan["cases"].items():
            assert full["cases"][k] == v
        if args.batch == "pilot":
            assert plan == full
    if args.action == "inspect":
        if args.case not in plan["cases"]:
            ap.error("Select a case ID from the registered plan.")
        print(requests[args.case])
        return
    if args.action == "replay":
        replay(plan, out)
        return
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    cli = subprocess.check_output(["codex", "--version"], text=True).strip()
    for i, k in enumerate(plan["sequence"], 1):
        if args.case and k != args.case:
            continue
        folder = out / f"{i:02}-{k}"
        folder.mkdir(parents=True, exist_ok=False)
        info = {"case": k, "model_requested": plan["model"], "effort": plan["effort"],
                "protocol_commit": commit, "cli": cli, "started_utc": datetime.now(timezone.utc).isoformat(),
                "prompt_sha256": digest(requests[k]), "status": "started"}
        save(folder / "result.json", info)
        reply, timing = execute(requests[k], plan)
        info.update(timing)
        if reply is not None:
            raw = reply.encode("utf8")
            (folder / "response.txt").write_bytes(raw)
            info["response_sha256"] = hashlib.sha256(raw).hexdigest()
        info["checks"] = grade(reply, plan["cases"][k]) if info["status"] == "completed" else {}
        save(folder / "result.json", info)
        print(i, k, info["status"], info["checks"], flush=True)


if __name__ == "__main__":
    main()
