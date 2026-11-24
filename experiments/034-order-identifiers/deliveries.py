"""Select literal, ordered, safe CSV deliveries prior to desktop import."""
import csv
import hashlib
import io
import json
import sys
from pathlib import Path
from prepare import STUDY, plan


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def deliveries():
    pilot = read(STUDY/"pilot.json")
    assert pilot == plan()
    out = []
    for i,name in enumerate(pilot["sequence"],1):
        run = f"{i:02}-{name}"
        directory = STUDY/"runs/pilot"/run
        assert read(directory/"result.json")["status"] == "completed"
        raw = (directory/"response.txt").read_bytes()
        try:
            rows = list(csv.reader(io.StringIO(raw.decode()),strict=True))
        except csv.Error:
            rows = []
        expected = pilot["cases"][name]["expected"]
        eligible = rows == expected
        out.append(dict(run=run,sha256=hashlib.sha256(raw).hexdigest(),eligible=eligible,
                        rows=rows if eligible else None))
    return out

if __name__=="__main__":
    dest = Path(sys.argv[1])
    dest.write_bytes((json.dumps(deliveries(),indent=2)+"\n").encode())
