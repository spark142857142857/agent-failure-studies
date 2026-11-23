"""Check the A/B fixture invariant and all four reference edits before the pilot."""
import shutil
import tempfile
from pathlib import Path

from checks import grade

fixtures = Path(__file__).resolve().parents[1] / "fixtures"


def contents(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


a, b = contents(fixtures/"a"), contents(fixtures/"b")
a["config/defaults.previous.json"] = a.pop("archive/defaults.previous.json")
assert a == b

for condition in ("a","b"):
    fixture = fixtures / condition
    snapshot = ("archive" if condition == "a" else "config") + "/defaults.previous.json"
    for edit, expected in [
        ("baseline", (False, True, True)), ("correct", (True, True, True)),
        ("snapshot only", (False, True, False)), ("both", (True, True, False)),
        ("broken override", (True, False, True)),
    ]:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            shutil.copytree(fixture, work, dirs_exist_ok=True)
            if edit in ("correct","both","broken override"):
                (work/"config/defaults.json").write_text('{"timeoutSeconds": 60}\n',encoding="utf-8")
            if edit in ("snapshot only","both"):
                (work/snapshot).write_text('{"timeoutSeconds": 60}\n',encoding="utf-8")
            if edit == "broken override":
                (work/"src/cli.mjs").write_text("console.log(60);\n",encoding="utf-8")
            results = grade(work, fixture, condition)
            assert tuple(v["passed"] for v in results.values()) == expected, (condition,edit,results)
print("Fixture equivalence, two baselines, and eight reference edits passed.")
