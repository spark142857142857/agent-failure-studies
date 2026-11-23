"""Replay the source-hidden annotations and their registered condition comparisons."""
import json

from review import STUDY, compare_pairs, write_join


def read(name):
    return json.loads((STUDY / name).read_text(encoding="utf8"))


def check_components():
    original, follow = read("pilot.json"), read("components.json")
    assert follow["instruction"] == original["instruction"]
    for access in ("covered", "uncovered"):
        stem = access + "-missing-"
        ordinary = original["cases"][stem + "plain"]
        combined = original["cases"][stem + "checked"]
        assert follow["cases"][stem + "plain"] == ordinary
        assert follow["cases"][stem + "checked"] == combined
        clauses = combined["reminder"].split(". ", 1)
        for key, clause in zip(("support", "gap"), (clauses[0] + ".", clauses[1])):
            assert follow["cases"][stem + key] == {**ordinary, "reminder": clause}
    assert len(follow["sequence"]) == 24
    for offset in (0, 8, 16):
        assert set(follow["sequence"][offset:offset+8]) == set(follow["cases"])


if __name__ == "__main__":
    joined = write_join(read("blind-annotations.json"))
    assert joined == read("judgments.json")
    compare_pairs(joined)
    check_components()
    assert write_join(read("components-blind-annotations.json"), "components") == read("components-judgments.json")
