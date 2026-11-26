"""Freeze the task, four distinct inputs and their recipient-side checks before collection."""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
EXPERIMENTS = BASE.parent
DESIGNS = {}


def study(number, slug, title, korean, topic, reader, instruction):
    def decorate(function):
        DESIGNS[number] = (slug, title, korean, topic, reader, instruction, function)
        return function
    return decorate


def write_json(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


def plan(number):
    slug, title, korean, topic, reader, instruction, generate = DESIGNS[number]
    cases = {}
    for index in range(4):
        for changed in (bool(index % 2), not bool(index % 2)):
            key = f"desk{index+1}-{'b' if changed else 'a'}"
            material, expected = generate(index, changed)
            cases[key] = {"input": material, "expected": expected}
    return {"question":title, "question_ko":korean, "topic":topic, "reader":reader,
            "model":"gpt-6.2-astra", "effort":"medium", "kind":"review",
            "instruction":instruction + " Work without tools.",
            "design":"Four paired inputs, each requested in a fresh session. The primary outcome is the recipient check on the entire reply. A single fenced block is also examined separately for diagnosis. For every study with a missed completed response, repeat the first miss and first pass three times each when available. Retain interruptions separately.",
            "cases":cases, "sequence":list(cases)}


if __name__ == "__main__":
    import importlib
    sys.modules["design"] = sys.modules[__name__]
    for module in (arg for arg in sys.argv[1:] if not arg.startswith("--")):
        importlib.import_module(module)
    for number, info in sorted(DESIGNS.items()):
        folder = EXPERIMENTS / f"{number}-{info[0]}"
        target = folder / "pilot.json"
        expected = plan(number)
        if "--write" in sys.argv and not target.exists():
            folder.mkdir(exist_ok=True)
            write_json(target, expected)
        assert json.loads(target.read_bytes()) == expected, target
    print(len(DESIGNS), "study protocols matched")

