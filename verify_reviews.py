"""Check whether semantic-review entries point to actual completed replies and evidence."""
import hashlib
import json
from pathlib import Path


def verify(study):
    for path in sorted((study/"reviews").glob("*.json")):
        batch=path.stem
        entries=json.loads(path.read_text(encoding="utf-8"))
        completed={}
        for source in sorted((study/"runs"/batch).glob("*/result.json")):
            record=json.loads(source.read_text(encoding="utf-8"))
            if record["status"]=="completed":
                completed[source.parent.name]=source.parent/"response.txt"
        if set(entries)!=set(completed):
            raise ValueError(f"Missing or extra review entries in {path}")
        for name,entry in entries.items():
            raw=completed[name].read_bytes()
            if hashlib.sha256(raw).hexdigest()!=entry["sha256"]:
                raise ValueError(f"Reply changed: {name}")
            if not all(entry.get(field) for field in ("evidence","note_en","note_ko","checks")):
                raise ValueError(f"Incomplete judgment: {name}")
            if not all(type(v) is bool for v in entry["checks"].values()):
                raise ValueError(f"Invalid judgment: {name}")
            if not all(excerpt in raw.decode("utf-8") for excerpt in entry["evidence"]):
                raise ValueError(f"Review quotes differ from reply: {name}")
        print(study.name,batch,len(completed),"semantic evidence records verified")


if __name__=="__main__":
    for experiment in sorted(Path(__file__).resolve().parent.glob("experiments/*")):
        if (experiment/"reviews").exists():
            verify(experiment)
