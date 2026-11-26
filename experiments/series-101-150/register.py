"""Rebuild frozen paired prompts and expected results from each study's source function."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
EXPERIMENTS = BASE.parent
STUDIES = {}


def study(number, slug, question, korean, topic, header, instruction):
    def register(function):
        STUDIES[number] = (slug, question, korean, topic, header.split(","), instruction, function)
        return function
    return register


def csv_rows(*rows):
    return [[str(field) for field in row] for row in rows]


def make_plan(number, info, batch):
    slug, question, korean, topic, header, instruction, function = info
    cases, sequence = {}, []
    for index in (range(3) if batch == "pilot" else range(3, 6)):
        for changed in (bool(index % 2), not bool(index % 2)):
            key = f"form{index + 1}-{'b' if changed else 'a'}"
            record = function(index, changed)
            prompt, rows = record[:2]
            case = {"input": prompt, "expected": [header, *rows]}
            if len(record) == 3:
                name = record[2]
                path = EXPERIMENTS / f"{number}-{slug}" / name
                case["images"] = {name: hashlib.sha256(path.read_bytes()).hexdigest()}
            cases[key] = case
            sequence.append(key)
    return {"model": "gpt-6.2-astra", "effort": "medium", "kind": "csv", "question": question,
            "question_ko": korean, "topic": topic,
            "design": "Six matched pairs of fictional records across two preregistered panels. Each request starts fresh. Change one decision-relevant fact within each pair. The later panel uses reserved inputs from the same generator. Grade the CSV header and the multiset of output rows. After collection repeat the earliest missed prompt four times and the earliest passing prompt twice, when available, for each study with a miss. Preserve all outcomes.",
            "instruction": instruction + " Work from the supplied material without tools. Return only CSV with header " + ",".join(header) + ".",
            "cases": cases, "sequence": sequence}


if __name__ == "__main__":
    import sys
    sys.modules["register"] = sys.modules[__name__]
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("modules", nargs="+")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for module in args.modules:
        importlib.import_module(module)
    for number, info in sorted(STUDIES.items()):
        for batch in ("pilot","transfer"):
            spec = make_plan(number, info, batch)
            target = EXPERIMENTS / f"{number}-{info[0]}" / (batch + ".json")
            if args.write:
                target.parent.mkdir(exist_ok=True)
                if target.exists() and json.loads(target.read_bytes()) != spec:
                    raise ValueError(f"Existing registered plan differs: {target}")
                target.write_bytes((json.dumps(spec, ensure_ascii=False, indent=2) + "\n").encode())
            else:
                assert json.loads(target.read_bytes()) == spec, target
    print(len(STUDIES), "study generators matched both panels")
