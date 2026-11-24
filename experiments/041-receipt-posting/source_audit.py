"""Compare frozen editorial readings against issuer labels and collected predictions."""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
from source import STUDY,read,save
from verify_keys import FIELDS,equivalent_number

def equal(a,b):
    if a is None or b is None:return None
    return Counter(map(equivalent_number,a))==Counter(map(equivalent_number,b))
def validate(readings,source,complete):
    assert set(readings)<=set(source)
    if complete:assert set(readings)==set(source)
    for k,r in readings.items():
        assert set(r)=={"total","cash","change","note","read_utc"}
        assert isinstance(r["note"],str) and datetime.fromisoformat(r["read_utc"].replace("Z","+00:00")).utcoffset() is not None
        for f in FIELDS:
            v=r[f]
            assert v is None or isinstance(v,list) and all(isinstance(x,str) and x for x in v),(k,f,v)
def compare(complete):
    source=read(STUDY/"source-records.json")
    readings=read(STUDY/"source-audit.json")
    validate(readings,source,complete)
    rows={}
    counts=Counter()
    for k,r in sorted(readings.items()):
        fields={}
        for f in FIELDS:
            matches=equal(r[f],source[k]["expected"][f])
            counts["unreadable" if matches is None else "same" if matches else "different"]+=1
            fields[f]=dict(printed=r[f],published=source[k]["expected"][f],agrees=matches)
        rows[k]=fields
    return rows,counts
if __name__=="__main__":
    ap=ArgumentParser();ap.add_argument("action",choices=["progress","write","check"])
    act=ap.parse_args().action
    rows,counts=compare(act!="progress")
    print(len(rows),"reviewed receipts",dict(counts))
    if act=="write":save(STUDY/"source-audit-comparison.json",rows)
    if act=="check":assert read(STUDY/"source-audit-comparison.json")==rows
