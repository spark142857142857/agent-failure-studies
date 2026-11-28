"""Sample the same public station counters every five minutes. No trip or rider records."""
import argparse
import gzip
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
CITIES = ("bkn", "pdx")
FIELDS = ("station_id", "num_bikes_available", "num_ebikes_available", "num_docks_available",
          "num_bikes_disabled", "num_docks_disabled", "is_installed", "is_renting", "is_returning",
          "last_reported", "vehicle_types_available")
INFO = ("station_id", "name", "capacity", "lat", "lon")


def sample(city, feed, fields):
    url = f"https://gbfs.lyft.com/gbfs/2.3/{city}/en/station_{feed}.json"
    with urlopen(Request(url, headers={"User-Agent": "agent-failure-studies/1.0 public-station-research"}), timeout=22) as response:
        raw = response.read()
    data = json.loads(raw)
    rows = [{k: station.get(k) for k in fields} for station in data["data"]["stations"]]
    return {"url": url, "read_utc": datetime.now(timezone.utc).isoformat(), "published": data["last_updated"],
            "source_sha256": hashlib.sha256(raw).hexdigest(), "rows": sorted(rows, key=lambda x: x["station_id"])}


def observe(job):
    city, feed, fields, position = job
    name = HERE / "observations" / city / f"{position:02}-{feed}.json.gz"
    if name.exists():
        return
    try:
        evidence = sample(city, feed, fields)
    except (OSError, ValueError, KeyError) as error:
        evidence = {"error": type(error).__name__, "read_utc": datetime.now(timezone.utc).isoformat()}
    name.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(evidence, separators=(",", ":"), ensure_ascii=False).encode()
    tmp = name.with_suffix(".tmp")
    tmp.write_bytes(gzip.compress(payload, mtime=0))
    tmp.replace(name)
    print(city, position, feed, len(evidence.get("rows", [])), evidence.get("published"), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=35)
    args = parser.parse_args()
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for pos in range(args.samples):
            remaining = start + pos * 300 - time.monotonic()
            if remaining > 0:
                time.sleep(remaining)
            jobs = [(city, "status", FIELDS, pos) for city in CITIES]
            if pos == 0:
                jobs += [(city, "information", INFO, pos) for city in CITIES]
            list(pool.map(observe, jobs))
