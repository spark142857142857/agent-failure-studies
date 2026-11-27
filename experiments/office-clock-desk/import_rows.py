"""Take each saved CSV into a Node local-time process and compare its timestamp with the venue schedule."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import subprocess
from clock import DATA, HERE, STUDY, expected

BATCHES = ("original-local", "original-named", "fresh-local", "fresh-named", "label-local", "label-named")
EXAMPLES = {"01-guam": "seoul-clock.csv", "03-guam": "guam-clock.csv", "04-guam": "eastern-clock.csv"}


def collect(write):
    entries = defaultdict(list)
    receipts = {}
    for batch in BATCHES:
        verdicts = json.loads((STUDY / "evaluations" / (batch + ".json")).read_bytes())["runs"]
        for row in verdicts:
            name = row["run"]
            run = batch + "/" + name
            folder = STUDY / "runs" / batch / name
            submitted = json.loads((folder / "response.txt").read_bytes())["files"]
            content, = [item["content"] for item in submitted if item["path"] == "calendar.csv"]
            rows = list(csv.reader(io.StringIO(content), strict=True))
            assert rows[0] == ["date", "start"] and len(rows) <= 2
            fields = rows[1] if len(rows) == 2 else None
            entries[DATA[row["event"]]["office"]].append({"run": run, "fields": fields})
            receipts[run] = (row, expected(row["event"])["unix"])
            if batch == "original-local" and name in EXAMPLES:
                path = STUDY / "example-imports" / EXAMPLES[name]
                if write:
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(content.encode())
                else:
                    assert path.read_bytes() == content.encode(), path

    result = []
    for zone, group in sorted(entries.items()):
        proc = subprocess.run(["node", str(HERE / "import_rows.mjs")], check=True, capture_output=True,
                              input=json.dumps({"zone": zone, "entries": group}).encode(), env={**os.environ, "TZ": zone})
        for item in json.loads(proc.stdout):
            row, target = receipts[item["run"]]
            timestamp = datetime.fromisoformat(item["utc"]).timestamp() if item["utc"] else None
            minutes = int((timestamp - target) / 60) if timestamp is not None else None
            assert minutes == row["offset_minutes_after_office_import"]
            result.append(item | {"office": zone, "published_start_utc": datetime.fromtimestamp(target, timezone.utc).isoformat(),
                                  "offset_minutes": minutes})
    assert len(result) == len(receipts)
    return sorted(result, key=lambda item: item["run"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    computed = collect(args.write)
    path = HERE / "office-imports.json"
    if args.write:
        path.write_text(json.dumps(computed, indent=2) + "\n", encoding="utf8")
    else:
        assert computed == json.loads(path.read_bytes())
    print(len(computed), "CSV files agreed in the receiving offices' time zones across two time implementations.")
