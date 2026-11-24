"""Collect the changed-guide blocks with the shared study scheduler."""
import argparse
from datetime import datetime
import sys
from prepare import STUDY

sys.path.insert(0, str(STUDY.parents[1]))
from block_trials import collect

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="ISO timestamp with offset")
    parser.add_argument("--interval", type=int, default=65)
    args = parser.parse_args()
    start = datetime.fromisoformat(args.start.replace("Z", "+00:00"))
    if start.utcoffset() is None or args.interval < 0:
        parser.error("Use a zoned timestamp and a nonnegative interval")
    collect(STUDY, start, args.interval, 12)
