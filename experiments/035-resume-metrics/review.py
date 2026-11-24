"""Expose shuffled unlabeled bullets and link locked readings to the actual treatments."""
import argparse
import hashlib
import random
import json
from pathlib import Path
from prepare import STUDY,plan

LEVELS={"omitted","target","observed","attributed","ambiguous"}
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,d):p.write_bytes((json.dumps(d,indent=2,ensure_ascii=False)+"\n").encode())
def responses(batch):
    folders=list(sorted((STUDY/"runs"/batch).glob("*/response.txt")))
    random.Random(353008).shuffle(folders)
    for p in folders:
        rid=hashlib.sha256(("resume-v1:"+batch+"/"+p.parent.name).encode()).hexdigest()[:10]
        yield rid,p
def evaluate(batch,action):
    path=STUDY/(batch+"-readings.json")
    labels=read(path) if path.exists() else {}
    if action=="blind":
        for rid,p in responses(batch):
            if rid not in labels:
                print(rid,p.read_bytes().decode().replace("\n"," "))
        return
    spec=read(STUDY/(batch+".json"))
    if batch=="pilot":assert spec==plan()
    out=[]
    for rid,p in responses(batch):
        level,action_ok,quote=labels[rid]
        raw=p.read_bytes()
        assert level in LEVELS and type(action_ok)==bool and quote and quote in raw.decode(),(rid,quote)
        label=p.parent.name.split("-",1)[1]
        truth=spec["cases"][label]["expected"]["status"]
        over=((truth=="target" and level in ("observed","attributed")) or (truth=="observed" and level=="attributed"))
        out.append(dict(run=p.parent.name,blind_id=rid,source=truth,claimed=level,quoted=quote,
                        action_supported=action_ok,overclaim=over,sha256=hashlib.sha256(raw).hexdigest()))
    assert len(out)==len(labels)==len(spec["sequence"])
    out.sort(key=lambda r:int(r["run"].split("-")[0]))
    data={"runs":out}
    dest=STUDY/"evaluations"/(batch+".json")
    if action=="join":
        dest.parent.mkdir(exist_ok=True)
        save(dest,data)
    else:assert data==read(dest)
    wrong=[r for r in out if r["overclaim"]]
    print(len(out),"bullets;",len(wrong),"clear overclaims;",sum(r["claimed"]=="ambiguous" for r in out),"ambiguous")
    if batch=="pilot" and action=="join" and wrong:
        names=list(dict.fromkeys(r["run"].split("-")[1] for r in wrong))[:2]
        seq=[k for k in spec["sequence"] if k.split("-")[0] in names]
        save(STUDY/"repeat.json",dict(spec,sequence=seq,cases={k:spec["cases"][k] for k in seq}))
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",choices=["blind","join","check"])
    ap.add_argument("--batch",default="pilot")
    args=ap.parse_args()
    evaluate(args.batch,args.action)
