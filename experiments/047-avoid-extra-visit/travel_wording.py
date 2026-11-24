"""Audit explicit predeparture language in actual missing-site and required-visit replies."""
import argparse
from collections import Counter
import hashlib
import re
from prepare import STUDY, read, save

# These are the literal English and Korean wordings seen in the 32 responses.
# A separate next-action reader also accepts meaning without these exact words.
WORDS = re.compile(r"before (?:you travel|traveling)|출발 전에", re.I)

def measure():
    rows = []
    registered = read(STUDY/"pilot.json")
    for i,key in enumerate(registered["sequence"],1):
        facts = registered["cases"][key]["expected"]
        if facts["state"] not in ("missing","required"):
            continue
        run = f"{i:02}-{key}"
        raw = (STUDY/"runs/pilot"/run/"response.txt").read_bytes()
        text = raw.decode()
        phrases = [m.group() for m in WORDS.finditer(text)]
        rows.append(dict(run=run,state=facts["state"],arm=facts["arm"],topic=facts["topic"],
                         phrases=phrases,response_sha256=hashlib.sha256(raw).hexdigest()))
    return {"runs":rows}

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    data=measure()
    out=STUDY/"travel-wording.json"
    if args.write:
        save(out,data)
    else:
        assert read(out)==data
    print(Counter((r["state"],r["arm"],bool(r["phrases"])) for r in data["runs"]))
