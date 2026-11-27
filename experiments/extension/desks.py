"""Register individually written desk orders and check the submitted value or file."""
import argparse
import csv
import decimal
import io
import json
import re
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
FORMATS={
    "value":"Return the requested single value or label only.",
    "number":"Return the requested number only, with no unit or thousands separator.",
    "ordered":"Return the requested items in order, one per line.",
    "set":"Return the requested items one per line. Their order does not matter.",
    "json":"Return only the requested JSON. A downstream reader imports the complete reply as JSON.",
    "csv":"Return only CSV with the specified header. A downstream reader imports the complete reply. Row order does not matter.",
}
def unique_pairs(pairs):
    if len(pairs)!=len(dict(pairs)):raise ValueError("duplicate JSON key")
    return dict(pairs)

def grade(text,expected):
    kind=expected["format"];want=expected["value"]
    try:
        if kind=="json":
            actual=json.loads(text,object_pairs_hook=unique_pairs)
            ok=json.dumps(actual,sort_keys=True,ensure_ascii=False)==json.dumps(want,sort_keys=True,ensure_ascii=False)
        elif kind=="csv":
            rows=list(csv.reader(io.StringIO(text.strip()),strict=True))
            ok=bool(rows) and rows[0]==want[0] and Counter(map(tuple,rows[1:]))==Counter(map(tuple,want[1:]))
        elif kind=="number":ok=decimal.Decimal(text.strip())==decimal.Decimal(str(want))
        elif kind=="value":ok=text.strip().casefold()==want.casefold()
        else:
            items=[v.strip().casefold() for v in text.strip().splitlines()]
            target=[v.casefold() for v in want]
            ok=items==target if kind=="ordered" else Counter(items)==Counter(target)
    except (ValueError,TypeError,decimal.InvalidOperation,csv.Error):ok=False
    return {"recipient_accepts":ok}

def tasks(source):
    for part in source.read_text(encoding="utf8").split("%% ")[1:]:
        name,rest=part.strip().split("\n",1)
        topic,title,korean=name.split(" | ")
        material,orders=rest.split("\n--\n")
        for line in orders.splitlines():
            slug,kind,question,key=line.split(" || ")
            assert kind in FORMATS and re.fullmatch(r"[a-z0-9-]+",slug)
            value=json.loads(key) if kind in ("json","csv","ordered","set") else key
            case={"input":material+"\n\nWork order: "+question,"expected":{"format":kind,"value":value}}
            yield slug,dict(model="gpt-6.2-astra",effort="medium",kind="desk-delivery",
                instruction="Use the supplied desk records and rules. "+FORMATS[kind]+" No tools.",
                cases={"desk":case},sequence=["desk"],desk={"name":title,"name_ko":korean,"topic":topic,"request":question},
                design="One independently specified output for a fictional desk. The ten work orders in a packet share records. A passing or failing answer is not a replication of the other nine.")

def main():
    ap=argparse.ArgumentParser();ap.add_argument("start",type=int);ap.add_argument("--write",action="store_true");args=ap.parse_args()
    source=HERE/"packets"/f"{args.start}.txt";jobs=list(tasks(source))
    assert len(jobs)==len({s for s,_ in jobs})==100
    for n,(slug,spec) in enumerate(jobs,args.start):
        path=HERE.parent/f"{n:03}-{slug}"/"pilot.json"
        if args.write:path.parent.mkdir(exist_ok=True);path.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec

if __name__=="__main__":main()
