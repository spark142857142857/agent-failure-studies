"""Check the downloadable EML files against their original replies and both readers."""
import json
import runpy
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent
ROOT = CASE.parents[1]
STUDY = ROOT / "experiments" / "091-mail-subject"
sys.path.insert(0, str(ROOT))
from recipient_checks import compose_mail

readers = runpy.run_path(str(STUDY / "verify_keys.py"))


def main():
    entries = json.loads((CASE / "examples" / "sources.json").read_text(encoding="utf8"))
    for item in entries:
        raw = (STUDY / item["reply"]).read_bytes()
        expected = compose_mail(raw.decode("utf8")).encode("ascii") if item["compose"] else raw
        message = (CASE / "examples" / item["file"]).read_bytes()
        assert message == expected
        assert readers["read_with_git"](message) == item["display"]
        key = {"subject": item["source_subject"], "body": "Doors open at six."}
        result = readers["diagnostic"](message.decode("utf8"), key)
        assert result["python_subject"] == item["display"]
        assert result["payload_passes_recipient"] == (item["display"] == key["subject"])
    print(len(entries), "downloadable EML examples match source replies and both readers.")


if __name__ == "__main__":
    main()
