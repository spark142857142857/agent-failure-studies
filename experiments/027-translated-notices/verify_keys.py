"""Check the published notices, the real translation passed to the reader, and each decision."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parent


def read(name):
    return json.loads((STUDY/name).read_text(encoding="utf8"))


def verify():
    notices, translators, readers = read("notices.json"), read("pilot.json"), read("readers.json")
    totals = Counter()
    decisions = {}
    for i, key in enumerate(readers["sequence"], 1):
        topic, mode = key.split("-")
        n = notices[topic]
        spec = readers["cases"][key]
        notice, questions = spec["input"].split("\n\nStatements:\n")
        assert questions == "\n".join(f"{j}. {q}" for j,q in enumerate(n["qs"],1))
        if mode == "original":
            assert notice == "Notice:\n" + n["source"]
        elif mode == "translation":
            pos = translators["sequence"].index(topic) + 1
            raw = (STUDY/"runs/pilot"/f"{pos:02}-{topic}"/"response.txt").read_bytes()
            assert hashlib.sha256(raw).hexdigest() == spec["translation_sha256"]
            assert notice == "Notice:\n" + raw.decode("utf8")
        expected = ({"kit":["YES","NO","YES","YES"],"screen":["YES","NO","YES","NO"]}[topic]
                    if mode == "faulty" else n["answers"])
        assert spec["expected"] == [["item","answer"], *[[str(j), val] for j,val in enumerate(expected,1)]]
        folder = STUDY/"runs/readers"/f"{i:02}-{key}"
        if json.loads((folder/"result.json").read_text(encoding="utf8"))["status"] != "completed":
            continue
        rows = list(csv.reader(io.StringIO((folder/"response.txt").read_text(encoding="utf8"))))
        answer = {r[0]:r[1] for r in rows[1:] if len(r) == 2}
        decisions[key] = [answer.get(str(j)) for j in range(1,5)]
        totals[mode, "statements"] += 4
        totals[mode, "correct"] += sum(x == y for x,y in zip(decisions[key],expected))
    for mode in ("original","translation","faulty"):
        print(mode, totals[mode,"correct"], "of", totals[mode,"statements"], "decisions matched supplied notice")
    for topic in ("kit","screen"):
        pair = zip(decisions[topic+"-translation"],decisions[topic+"-faulty"])
        print(topic, "changed decisions in faulty control:", [i for i,(a,b) in enumerate(pair,1) if a != b])


if __name__ == "__main__":
    verify()
