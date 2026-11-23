"""Collect six blocks sequentially, spacing starts without limiting a model turn."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--interval-minutes", type=float, default=16)
    args = parser.parse_args()
    spec = json.loads((STUDY / "pilot.json").read_text(encoding="utf8"))
    first = time.monotonic()
    for pos, case in enumerate(spec["sequence"], 1):
        block, offset = divmod(pos - 1, len(spec["cases"]))
        if offset == 0:
            time.sleep(max(0, first + block * args.interval_minutes * 60 - time.monotonic()))
            print("Starting block", block + 1, flush=True)
        subprocess.run([sys.executable, str(ROOT / "text_trials.py"), "run", STUDY.name,
                        "--position", str(pos), "--output-dir", str(args.output_dir.resolve())],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
