"""Replay the source-hidden annotations and their registered condition comparisons."""
import json

from review import STUDY, compare_pairs, write_join


def read(name):
    return json.loads((STUDY / name).read_text(encoding="utf8"))


if __name__ == "__main__":
    joined = write_join(read("blind-annotations.json"))
    assert joined == read("judgments.json")
    compare_pairs(joined)
