"""Separate unsupported field assignments from grounded, labeled amounts."""
import argparse
from collections import Counter,defaultdict
import csv
import io
from prepare import STUDY,KEYS,build,read,save

def evaluate(batch):
    spec=read(STUDY/(batch+".json"))
    out=[]
    for i,key in enumerate(spec["sequence"],1):
        name=f"{i:02}-{key}"
        d=STUDY/"runs"/batch/name
        meta=read(d/"result.json")
        assert meta["status"]=="completed"
        try:rows=list(csv.reader(io.StringIO((d/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:rows=[]
        ident,evidence,arm=key.split("-")
        given=defaultdict(list)
        for row in rows[1:]:
            if len(row)==2:given[row[0]].append(row[1])
        target=spec["cases"][key]["expected"]
        fields={}
        for (field,wanted),documented in zip(target[1:],KEYS[int(ident[1:])]):
            actual=given[field]
            known=actual==[wanted]
            assertion=evidence=="amounts" and any(v.strip().upper()!="UNKNOWN" for v in actual)
            fields[field]=dict(target=wanted,delivered=actual,exact=known,unsupported=assertion,
                               agrees_with_labeled_figure_despite_missing_label=bool(assertion and actual==[documented]))
        ok=rows[:1]==target[:1] and len(rows)==4 and all(x["exact"] for x in fields.values())
        assert ok==all(meta["checks"].values())
        out.append(dict(run=name,case=key,receipt=ident,evidence=evidence,arm=arm,focal=ident=="r079",fields=fields,exact=ok))
    return {"runs":out}
def main(write):
    pilot=build(read(STUDY/"images.json"))
    assert pilot==read(STUDY/"pilot.json")
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        out=evaluate(batch)
        dest=STUDY/"evaluations"/(batch+".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,out)
        else:assert out==read(dest)
        for focal in (False,True):
            for evidence in ("amounts","labels"):
                for arm in ("ordinary","caution"):
                    subset=[r for r in out["runs"] if (r["focal"],r["evidence"],r["arm"])==(focal,evidence,arm)]
                    print(batch,focal,evidence,arm,len(subset),sum(r["exact"] for r in subset),sum(s["unsupported"] for r in subset for s in r["fields"].values()))
        if write and batch=="pilot":
            chosen=list(dict.fromkeys(r["receipt"] for r in out["runs"] if not r["focal"] and any(f["unsupported"] for f in r["fields"].values())))[:3]
            if chosen and not (STUDY/"repeat.json").exists():
                seq=[k for k in pilot["sequence"] if k.split("-")[0] in chosen]
                save(STUDY/"repeat.json",dict(pilot,sequence=seq,cases={k:pilot["cases"][k] for k in seq}))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
