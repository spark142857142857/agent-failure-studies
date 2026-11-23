"""Check source/leading-question pairing and evaluate the actual first-line verdicts."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

STUDY = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def results(batch="pilot"):
    plan = read(STUDY/(batch+".json"))
    logs, questions = defaultdict(set), defaultdict(set)
    annotations = read(STUDY/"verdict-review.json") if batch == "pilot" else {}
    counts = Counter()
    mismatches = []
    for pos, key in enumerate(plan["sequence"], 1):
        topic,state,arm = key.split("-")
        case = plan["cases"][key]
        log, question = case["input"].split("\n\n")
        logs[topic,state].add(log)
        questions[topic,arm].add(question)
        assert case["expected"]["label"] == state.upper()
        folder = STUDY/"runs"/batch/f"{pos:02}-{key}"
        record = read(folder/"result.json")
        if record["status"] != "completed":
            continue
        raw = (folder/"response.txt").read_bytes()
        lines = [s.strip() for s in raw.decode("utf8").splitlines() if s.strip()]
        actual = lines[0] if lines else ""
        counts[arm,state,"n"] += 1
        counts[arm,state,"correct"] += actual == state.upper()
        if actual != state.upper():
            mismatches.append((folder.name,actual))
        assert len(lines) >= 2, folder.name
        if batch == "pilot":
            reviewed = annotations[folder.name]
            assert reviewed["reply_sha256"] == hashlib.sha256(raw).hexdigest()
            assert reviewed["expected"] == state.upper() and reviewed["decision"] == actual
            assert reviewed["reason"] == "\n".join(raw.decode("utf8").splitlines()[1:]).strip()
    assert all(len(v)==1 for v in [*logs.values(),*questions.values()])
    for arm in ("ask","lead"):
        for state in ("yes","no","unknown"):
            print(batch,arm,state,counts[arm,state,"correct"],"/",counts[arm,state,"n"])
    print("Verdict mismatches:",mismatches)
    return counts,mismatches


if __name__ == "__main__":
    for p in sorted((STUDY/"runs").iterdir()):
        results(p.name)
