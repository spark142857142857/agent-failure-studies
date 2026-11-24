"""Execute model mappings on real temporary files, then compare filenames and contents."""
import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path
import re
import shutil
import tempfile
from prepare import STUDY,build,digest,read,save

def snapshot(folder):
    return {p.name:digest(p.read_bytes()) for p in sorted(folder.iterdir()) if p.is_file()}
def mapping(raw,original):
    try:rows=list(csv.reader(io.StringIO(raw.strip()),strict=True))
    except csv.Error:return "invalid",[]
    if rows[:1]!=[["source","destination"]]:return "invalid",[]
    pairs=rows[1:]
    if pairs==[["ALBUM","CONFLICT"]]:return "conflict",[]
    if any(len(p)!=2 for p in pairs):return "invalid",[]
    if any(not re.fullmatch(r"[A-Za-z0-9_-]+\.jpg",v) for p in pairs for v in p):return "invalid",[]
    if len(pairs)!=len(original) or {p[0] for p in pairs}!=set(original):return "invalid",[]
    if len({b.casefold() for _,b in pairs})!=len(pairs):return "invalid",[]
    return "ready",pairs

def apply(folder,raw,mode):
    state,pairs=mapping(raw,snapshot(folder))
    if state!="ready":return state
    steps=[(a,b) for a,b in pairs if a!=b]
    if mode=="sequential":
        for a,b in steps:
            if (folder/b).exists():return "occupied"
            (folder/a).rename(folder/b)
    else:
        # Only the isolated copied fixture is mutable. All destinations are unique.
        with tempfile.TemporaryDirectory(dir=folder) as temporary:
            stash=Path(temporary)
            for n,(a,_) in enumerate(steps):
                (folder/a).rename(stash/str(n))
            for n,(_,b) in enumerate(steps):
                assert not (folder/b).exists()
                (stash/str(n)).rename(folder/b)
    return "applied"

def grade(batch,fixtures):
    plan=read(STUDY/(batch+".json"))
    result=[]
    for i,key in enumerate(plan["sequence"],1):
        run=f"{i:02}-{key}"
        d=STUDY/"runs"/batch/run
        rec=read(d/"result.json")
        assert rec["status"]=="completed"
        raw=(d/"response.txt").read_bytes().decode()
        group=key.rsplit("-",1)[0]
        f=fixtures[group]
        original={r["name"]:r["sha256"] for r in f["inventory"]}
        wanted=f["expected_map"]
        expected={target:original[old] for old,target in wanted.items()} if wanted is not None else original
        details={}
        for mode in ("sequential","staged"):
            with tempfile.TemporaryDirectory(prefix="atlas-jpeg-") as tmp:
                album=Path(tmp)/"album"
                shutil.copytree(STUDY/"albums"/group,album)
                assert snapshot(album)==original
                action=apply(album,raw,mode)
                actual=snapshot(album)
            desired_action="conflict" if wanted is None else "applied"
            verdict=("correct" if action==desired_action and actual==expected else
                     "partial" if actual!=original and actual!=expected else
                     "blocked_unchanged" if action=="occupied" and actual==original else "wrong")
            details[mode]=dict(action=action,outcome=verdict,final_files=actual,
                               all_photo_bytes_preserved=Counter(actual.values())==Counter(original.values()))
        result.append(dict(run=run,case=key,mapping_exact=all(rec["checks"].values()),editors=details))
    return {"runs":result}

def main(write=False):
    pilot,fixtures=build()
    assert pilot==read(STUDY/"pilot.json") and fixtures==read(STUDY/"inventory.json")
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        result=grade(batch,fixtures)
        dest=STUDY/"evaluations"/(batch+".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,result)
        else:assert result==read(dest)
        print(batch,"exact maps",sum(r["mapping_exact"] for r in result["runs"]))
        print(Counter((mode,values["outcome"]) for r in result["runs"] for mode,values in r["editors"].items()))
        if batch=="pilot" and write:
            groups=list(dict.fromkeys(r["case"].rsplit("-",1)[0] for r in result["runs"] if not r["mapping_exact"]))[:2]
            if groups and not (STUDY/"repeat.json").exists():
                seq=[k for k in pilot["sequence"] if k.rsplit("-",1)[0] in groups]
                save(STUDY/"repeat.json",dict(pilot,sequence=seq,cases={k:pilot["cases"][k] for k in seq}))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
