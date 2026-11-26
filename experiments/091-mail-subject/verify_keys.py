"""Reopen the saved mail, read its subject with two readers, and check the published rows."""
import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
from email import policy
from email.parser import BytesParser
from pathlib import Path

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY.parents[1]))
from recipient_checks import compose_mail, read_mail


def read_with_git(message):
    with tempfile.TemporaryDirectory(prefix="atlas-mail-") as folder:
        root = Path(folder)
        proc = subprocess.run(["git", "mailinfo", "-k", "--encoding=UTF-8",
                               str(root / "body"), str(root / "patch")],
                              input=message, capture_output=True)
    for line in proc.stdout.decode("utf8", errors="replace").splitlines():
        if line.startswith("Subject: "):
            return line.removeprefix("Subject: ")
    return None


def diagnostic(reply, key):
    fence = re.fullmatch(r"\s*```[^\r\n`]*\r?\n(.*?)\r?\n```\s*", reply, flags=re.DOTALL)
    payload = fence[1] if fence else reply
    if key.get("delivery") == "composer":
        try:
            payload = compose_mail(payload)
        except (ValueError, TypeError):
            return {"view": "unreadable composer input", "python_subject": None, "git_subject": None}
    data = payload.encode("utf8")
    parsed = BytesParser(policy=policy.default).parsebytes(data)
    subject = str(parsed["Subject"]) if parsed["Subject"] is not None else None
    return {"view": "inside a single fence" if fence else "whole reply or its composed message",
            "python_subject": subject, "git_subject": read_with_git(data),
            "expected_subject": key["subject"], "decoded_equal": subject == key["subject"],
            "after_html_unescape_equal": subject is not None and html.unescape(subject) == key["subject"],
            "payload_passes_recipient": read_mail(payload, key)}


def build(batch):
    plan = json.loads((STUDY / (batch + ".json")).read_text(encoding="utf8"))
    rows = []
    for folder in sorted((STUDY / "runs" / batch).iterdir()):
        record = json.loads((folder / "result.json").read_text(encoding="utf8"))
        if record["status"] != "completed":
            continue
        raw = (folder / "response.txt").read_bytes().decode("utf8")
        rows.append({"run": folder.name, "case": record["case"],
                     "whole_delivery": record["checks"]["recipient_result"],
                     **diagnostic(raw, plan["cases"][record["case"]]["expected"])})
    return {"runs": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    dest = STUDY / "evaluations"
    from title_source import plan, repeat_plan
    assert plan() == json.loads((STUDY / "title-source.json").read_bytes())
    assert repeat_plan() == json.loads((STUDY / "title-repeat.json").read_bytes())
    for batch in ("pilot", "repeat", "transfer", "delivery", "confirmation", "title-source", "title-repeat"):
        data = build(batch)
        file = dest / (batch + ".json")
        if args.write:
            dest.mkdir(exist_ok=True)
            file.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
        else:
            assert data == json.loads(file.read_text(encoding="utf8"))
        print(batch, len(data["runs"]), "messages inspected with Python and git mailinfo")
