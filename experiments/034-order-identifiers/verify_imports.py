"""Reconcile each native import against the exact inputs, quantities, and stored ID types."""
from collections import Counter,defaultdict
import csv
import hashlib
import io
from deliveries import STUDY,deliveries,read

def verify():
    native=read(STUDY/"import-observations.json")
    sources={d["run"]:d for d in deliveries()}
    groups={}
    for row in native["inputs"]:
        d=sources[row["source"]]
        group=row["group"]
        assert group not in groups and group==d["run"].split("-")[1]
        assert row["original_sha256"]==d["sha256"] and d["eligible"]
        quoted=io.StringIO(newline="")
        csv.writer(quoted,quoting=csv.QUOTE_ALL,lineterminator="\r\n").writerows(d["rows"])
        assert hashlib.sha256(quoted.getvalue().encode()).hexdigest()==row["quoted_sha256"]
        groups[group]=d["run"]
    totals=defaultdict(Counter)
    seen=set()
    for rec in native["results"]:
        run=groups[rec["group"]]
        assert rec["source"]==run
        mode=rec["method"]
        assert mode in ("quoted","format_after","import_text")
        assert (run,mode) not in seen
        seen.add((run,mode))
        values=sources[run]["rows"][1:]
        assert len(rec["rows"])==len(values)==9
        ids=[]
        for (identifier,item,quantity),r in zip(values,rec["rows"]):
            assert r["item"]==item and r["quantity"]==int(quantity) and r["quantity_type"]=="Double"
            ids.append((r["id_type"],r["id"]))
            counts=totals[mode]
            counts["rows"]+=1
            counts["text_exact"]+=r["id_type"]=="String" and r["id"]==identifier
            counts["display_exact"]+=r["display"]==identifier
        totals[mode]["colliding_pairs"]+=sum(n*(n-1)//2 for n in Counter(ids).values())
    assert len(seen)==len(groups)*3==18
    return dict(totals)
if __name__=="__main__":print(verify())
