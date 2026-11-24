"""Prepare six exact original deliveries plus RFC-quoted equivalents for native Excel."""
import argparse
import csv
import io
from pathlib import Path
from deliveries import STUDY,deliveries,read
import hashlib
import json

def prepare(destination):
    destination.mkdir(parents=True,exist_ok=True)
    seen=set()
    entries=[]
    for d in deliveries():
        group=d["run"].split("-")[1]
        if group in seen or not d["eligible"]:continue
        seen.add(group)
        source=STUDY/"runs/pilot"/d["run"]/"response.txt"
        original=source.read_bytes()
        quoted=io.StringIO(newline="")
        csv.writer(quoted,quoting=csv.QUOTE_ALL,lineterminator="\r\n").writerows(d["rows"])
        quote_bytes=quoted.getvalue().encode()
        assert list(csv.reader(io.StringIO(quote_bytes.decode())))==d["rows"]
        for mode,raw in (("original",original),("quoted",quote_bytes)):
            (destination/(group+"-"+mode+".csv")).write_bytes(raw)
        entries.append(dict(group=group,source=d["run"],original_sha256=d["sha256"],
                            quoted_sha256=hashlib.sha256(quote_bytes).hexdigest()))
    assert len(entries)==6
    (destination/"manifest.json").write_bytes((json.dumps(entries,indent=2)+"\n").encode())
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("directory",type=Path)
    prepare(ap.parse_args().directory)
