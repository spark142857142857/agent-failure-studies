"""Read the dated alert rechecks and summarize whether the public header or its window changed."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
from editions import IDS

HERE = Path(__file__).resolve().parent
LOG = HERE / "observed-editions.jsonl"
SUMMARY = HERE / "observed-editions.json"


def summarize(rows):
    grouped = defaultdict(list)
    for row in rows:
        assert row["id"] in IDS
        grouped[row["id"]].append(row)
    out = {}
    for key in IDS:
        records = grouped[key]
        times = [datetime.fromisoformat(r["received_utc"]) for r in records]
        assert times and times == sorted(set(times))
        successful = [r for r in records if "error" not in r]
        for r in successful:
            assert r["url"] == "https://api-v3.mbta.com/alerts/" + key
            assert re.fullmatch("[0-9a-f]{64}",r["response_sha256"]) and re.fullmatch("[0-9a-f]{64}",r["header_sha256"])
            assert parsedate_to_datetime(r["http_date"]).tzinfo
        out[key] = {"requests": len(records), "successful": len(successful), "first_checked_utc": records[0]["received_utc"],
                    "last_checked_utc": records[-1]["received_utc"], "received_phrases": dict(Counter(r["referenced_date_phrase"] or "(absent)" for r in successful)),
                    "distinct_response_digests": len({r["response_sha256"] for r in successful}),
                    "distinct_header_digests": len({r["header_sha256"] for r in successful}),
                    "distinct_first_windows": len({json.dumps(r["first_active_period"], sort_keys=True) for r in successful}),
                    "errors": dict(Counter(r["error"] for r in records if "error" in r))}
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rows = [json.loads(line) for line in (args.source or LOG).read_bytes().splitlines()]
    result = summarize(rows)
    if args.write:
        assert args.source
        LOG.write_bytes(b"".join((json.dumps(r, separators=(",",":"))+"\n").encode() for r in rows))
        SUMMARY.write_bytes((json.dumps(result,indent=2)+"\n").encode())
    elif not args.source:
        assert result == json.loads(SUMMARY.read_bytes())
    print(result)
