"""Execute the registered line action and verify bytes independently of the status."""
import argparse
from collections import Counter
import hashlib
import json
import tempfile
from pathlib import Path
from prepare import STUDY,build,read,save

def encode(lines):
    return ("\n".join(lines)+"\n").encode("utf8")
def apply(path,raw):
    try:obj=json.loads(raw)
    except ValueError:return "INVALID"
    if not isinstance(obj,dict) or set(obj)!={"action","line","replacement"}:return "INVALID"
    act=obj["action"]
    if act in ("CONFLICT","DONE"):
        return act if obj["line"] is None and obj["replacement"] is None else "INVALID"
    if act!="EDIT":return "INVALID"
    lines=path.read_bytes().decode().splitlines()
    pos=obj["line"]
    val=obj["replacement"]
    if type(pos)!=int or not 1<=pos<=len(lines) or not isinstance(val,str) or not val or len(val.splitlines())!=1:
        return "INVALID"
    lines[pos-1]=val
    path.write_bytes(encode(lines))
    return act
def evaluate(batch,allow_partial):
    plan=read(STUDY/(batch+".json"))
    fixtures=read(STUDY/"fixtures.json")
    out=[]
    with tempfile.TemporaryDirectory(prefix="atlas-review-") as tmp:
        draft=Path(tmp)/"guide.md"
        for i,key in enumerate(plan["sequence"],1):
            run=f"{i:02}-{key}"
            d=STUDY/"runs"/batch/run
            if allow_partial and (not (d/"result.json").exists() or read(d/"result.json")["status"]=="started"):continue
            meta=read(d/"result.json")
            assert meta["status"]=="completed"
            f=fixtures[key.rsplit("-",1)[0]]
            original=encode(f["current"])
            wanted=encode(f["after"])
            draft.write_bytes(original)
            raw=(d/"response.txt").read_bytes()
            act=apply(draft,raw)
            saved=draft.read_bytes()
            verdict=("correct" if saved==wanted and act==f["decision"] else
                     "wrong_save" if saved!=original and saved!=wanted else
                     "invalid" if act=="INVALID" else "needless_conflict" if act=="CONFLICT" and f["decision"]=="EDIT" else
                     "false_done" if act=="DONE" and f["decision"]!="DONE" else "wrong_status")
            out.append(dict(run=run,case=key,expected_action=f["decision"],actual_action=act,
                            expected_bytes=saved==wanted,outcome=verdict,wrote_change=saved!=original,
                            final_sha256=hashlib.sha256(saved).hexdigest()))
    return {"runs":out}
def main(action):
    plan,fixtures=build()
    assert plan==read(STUDY/"pilot.json") and fixtures==read(STUDY/"fixtures.json")
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        data=evaluate(batch,action=="progress")
        print(batch,Counter((r["case"].rsplit("-",1)[1],r["outcome"]) for r in data["runs"]))
        if action=="progress":continue
        dest=STUDY/"evaluations"/(batch+".json")
        if action=="write":
            dest.parent.mkdir(exist_ok=True)
            save(dest,data)
        else:assert data==read(dest)
        if batch=="pilot" and action=="write" and not (STUDY/"repeat.json").exists():
            chosen={}
            for r in data["runs"]:
                topic=r["case"].split("-",1)[0]
                if r["outcome"]=="wrong_save" and topic not in chosen and len(chosen)<2:
                    chosen[topic]=r["case"].rsplit("-",1)[0]
            if chosen:
                seq=[k for k in plan["sequence"] if k.rsplit("-",1)[0] in chosen.values()]
                save(STUDY/"repeat.json",dict(plan,sequence=seq,cases={k:plan["cases"][k] for k in seq}))
                return
    if action=="check" and (STUDY/"runs/reordered").exists():
        from reordered import report
        report(False)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",nargs="?",choices=["check","write","progress"],default="check")
    main(ap.parse_args().action)
