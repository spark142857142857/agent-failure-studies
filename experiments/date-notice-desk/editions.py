"""Recheck the two public alert records at a bounded interval; retain operational fields only."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import time
import urllib.request

IDS = ("1047073", "1001867")


def active_fields(identifier, raw, received, server_date):
    payload = json.loads(raw)["data"]
    assert payload["id"] == identifier
    a = payload["attributes"]
    return {"id":identifier,"received_utc":received,"http_date":server_date,
            "url":"https://api-v3.mbta.com/alerts/" + identifier, "response_sha256":hashlib.sha256(raw).hexdigest(),
            "updated_at":a["updated_at"],"first_active_period":a["active_period"][0],"period_count":len(a["active_period"]),
            "header_sha256":hashlib.sha256(a["header"].encode()).hexdigest(),
            "referenced_date_phrase":("Sunday, November 30" if "Sunday, November 30" in a["header"] else
                                      "7 AM - 4 PM weekdays" if "7 AM - 4 PM weekdays" in a["header"] else None)}


def sample(directory):
    directory.mkdir(exist_ok=True)
    for identifier in IDS:
        now = dt.datetime.now(dt.timezone.utc)
        row = {"id":identifier,"received_utc":now.isoformat(timespec="seconds")}
        try:
            url = "https://api-v3.mbta.com/alerts/" + identifier
            req = urllib.request.Request(url,headers={"User-Agent":"Transit research desk/1.0","Cache-Control":"no-cache"})
            with urllib.request.urlopen(req,timeout=20) as response:
                raw, date = response.read(), response.headers.get("Date")
            row = active_fields(identifier,raw,row["received_utc"],date)
        except (OSError, ValueError, KeyError) as exc:
            row["error"] = type(exc).__name__
        with (directory / "checks.jsonl").open("a",encoding="utf8") as f:
            f.write(json.dumps(row,separators=(",", ":")) + "\n")
        print(row["received_utc"],identifier,row.get("referenced_date_phrase"),row.get("error"),flush=True)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("--until",type=dt.datetime.fromisoformat,required=True)
    p.add_argument("--minutes",type=int,default=25)
    a=p.parse_args()
    finish = a.until.timestamp()
    tick = time.time()
    while tick <= finish:
        time.sleep(max(0,tick-time.time()))
        sample(a.directory)
        tick += a.minutes*60
