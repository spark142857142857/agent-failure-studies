"""Preserve operational readings alongside the original exact-match checks."""
import argparse
import hashlib
import json
import re
from relay import HERE,read,write
from field_counts import parse_verdict
def result_rows(folder,batch):
    return sorted((folder/"runs"/batch).glob("*/result.json"))
def row(path,raw):return {"run":path.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest()}
def json_value(text):
    try:return json.loads(text)
    except ValueError:return None
def normalize(v):
    if isinstance(v,dict):
        v=v.copy()
        if isinstance(v.get("room"),str):v["room"]=re.sub(r"(?<=\d)\s*호$","",v["room"])
        if v.get("location")=="Elm":v["location"]="Elm counter"
    return v
def review(folder,n,batch):
    spec=read(folder/(batch+".json"));entries=[]
    for path in result_rows(folder,batch):
        result=read(path);case=spec["cases"][result["case"]]
        if result["status"]!="completed":continue
        if 1055<=n<=1060:
            journal=path.parent/"journal.json"
            entries.append({"run":path.parent.name,"journal_sha256":hashlib.sha256(journal.read_bytes()).hexdigest(),**read(journal)})
            continue
        if n==1142:
            note=(path.parent/"note.txt").read_bytes();audit=(path.parent/"audit.txt").read_bytes();v=parse_verdict(audit.decode())
            quote=v.get("source");claim=v.get("claim")
            entries.append({"run":path.parent.name,"note_sha256":hashlib.sha256(note).hexdigest(),"audit_sha256":hashlib.sha256(audit).hexdigest(),
                "review":v,"claimed_words_in_note":isinstance(claim,str) and claim.casefold() in note.decode().casefold(),
                "cited_words_in_transcript":isinstance(quote,str) and quote.casefold() in case["input"].casefold()})
            continue
        raw=(path.parent/"response.txt").read_bytes();t=raw.decode();entry=row(path,raw)
        if 1080<=n<=1085 or 1037<=n<=1042:
            expected=case["expected"].get("value")
            if not isinstance(expected,dict):continue
            actual=json_value(t)
            # This particular desk uses "counter" as the name of the location field.
            if n==1038 and isinstance(actual,dict):
                actual={k:(v.replace(" counter","") if isinstance(v,str) else v) for k,v in actual.items()}
                expected={k:(v.replace(" counter","") if isinstance(v,str) else v) for k,v in expected.items()}
            expected=normalize(expected);actual=normalize(actual)
            entry.update(expected=expected,read=actual,meaning_matches=actual==expected,raw_checks=result["checks"])
        elif n==1044:
            vals=set(re.findall(r"(?<![A-Za-z0-9])\d+(?:,\d{3})*(?![A-Za-z0-9])",t))
            vals={int(v.replace(",","")) for v in vals}
            entry.update(sold_units_in_reply=case["selling_units"] in vals,unpacked_items_in_reply=case["individual_items"] in vals,
                         selling_units=case["selling_units"],individual_items=case["individual_items"])
        elif n in (1061,1062) or 1086<=n<=1088:
            entry["source_review"]=parse_verdict(t)
        else:raise ValueError(n)
        entries.append(entry)
    return {"runs":entries}
def exports():
    for folder in sorted(HERE.parent.glob("1???-*")):
        n=int(folder.name[:4])
        for group in sorted((folder/"runs").glob("*")):
            b=group.name
            if ((1037<=n<=1042 and b.startswith("reader")) or (n==1044 and b in ("fresh-as-sold","fresh-unpacked","fresh-unspecified"))
                or (1055<=n<=1060) or (n in (1061,1062) and b.startswith("panel-"))
                or (1080<=n<=1085 and ("only" in b or "with-thread" in b or b in {"repeated-note","payer-ledger","fresh-repayment-forms"}))
                or (1086<=n<=1088 and (b.startswith("audit-") or b=="tracker-readers")) or n==1142):
                yield folder/"evaluations"/(b+".json"),review(folder,n,b)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["export","verify"]);a=ap.parse_args()
    for p,data in exports():
        if a.action=="export":write(p,data)
        else:assert read(p)==data
