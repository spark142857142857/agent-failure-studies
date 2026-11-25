"""Show that the downloadable case files are exact renditions of the cited model responses."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parents[1] / "experiments"
SAMPLES = [
    ("060-player-captions", "21-keyboard-symbols-base", "vtt"),
    ("061-contact-cards", "09-form01-punctuation-ordinary", "vcf"),
]


def verify():
    for study, run, extension in SAMPLES:
        folder = STUDIES / study
        original = (folder / "runs" / "pilot" / run / "response.txt").read_bytes()
        fenced = re.fullmatch(rb"```[^\r\n]*\r?\n(.*?)\r?\n```", original, re.S)
        assert fenced
        native = json.loads((folder / "evaluations" / "pilot.json").read_text(encoding="utf8"))
        row = next(r for r in native["runs"] if r["run"] == run)
        for key, name, content in [("raw", "entire-reply", original), ("inner", "inside-fence", fenced[1])]:
            artifact = (HERE / "examples" / (name + "." + extension)).read_bytes()
            assert artifact == content
            assert hashlib.sha256(content).hexdigest() == row[key]["sha256"]
    print("Four downloadable files matched the cited responses and the payloads sent to their readers.")


if __name__ == "__main__":
    verify()
