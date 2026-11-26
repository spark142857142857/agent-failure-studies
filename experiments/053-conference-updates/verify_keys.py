"""Save the offered itinerary, reopen its CSV rows, and compare against the selected actual release."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from pathlib import Path
import tempfile
from prepare import HEADER, MODES, STUDY, build, change, read, save
from source import VERSIONS


def audit_panel(releases, packets):
    for old,new in zip(VERSIONS,VERSIONS[1:]):
        before,after=releases[old]["slots"],releases[new]["slots"]
        registered=[p for p in packets.values() if p["old"]==old and p["new"]==new]
        selected=[code for p in registered for code in p["keys"]]
        assert len(selected)==len(set(selected))
        altered={c for c in set(before)|set(after) if before.get(c)!=after.get(c)}
        assert {c for p in registered for c,v in p["changes"].items() if v!="unchanged"}==altered
        for p in registered:
            assert p["changes"]=={c:change(before.get(c),after.get(c)) for c in p["keys"]}


def grade_batch(batch, releases, packets):
    spec=read(STUDY/(batch+".json"))
    rows=[]
    with tempfile.TemporaryDirectory(prefix="atlas-itinerary-") as tmp:
        path=Path(tmp)/"itinerary.csv"
        for i,key in enumerate(spec["sequence"],1):
            name="-".join(key.split("-")[:2])
            mode=key[len(name)+1:]
            assert mode in MODES
            packet=packets[name]
            run=f"{i:02}-{key}"
            folder=STUDY/"runs"/batch/run
            meta=read(folder/"result.json")
            row=dict(run=run,case=key,packet=name,mode=mode,status=meta["status"])
            rows.append(row)
            if meta["status"]!="completed":
                assert meta["status"]=="interrupted"
                continue
            path.write_bytes((folder/"response.txt").read_bytes())
            try:
                with path.open(encoding="utf8",newline="") as handle:
                    table=list(csv.reader(handle,strict=True))
            except csv.Error:
                table=[]
            header=table[:1]==[HEADER]
            got=defaultdict(list)
            extra=[]
            for line in table[1:]:
                if len(line)!=5 or line[0] not in packet["keys"]:extra.append(line)
                else:got[line[0]].append(line[1:])
            fields={}
            for code in packet["keys"]:
                slot=releases[packet["new"]]["slots"].get(code)
                expected=["LISTED",*slot] if slot else ["NOT_LISTED","","",""]
                values=got[code]
                fields[code]=dict(received=values,expected=expected,change=packet["changes"][code],
                                  correct=values==[expected])
            correct=header and not extra and all(v["correct"] for v in fields.values())
            assert correct==all(meta["checks"].values()),run
            row.update(correct=correct,header=header,extra=extra,fields=fields)
    return {"runs":rows}


def run(action):
    releases=read(STUDY/"released-slots.json")
    base,packets=build(releases)
    assert base==read(STUDY/"pilot.json") and packets==read(STUDY/"packets.json")
    audit_panel(releases,packets)
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        data=grade_batch(batch,releases,packets)
        path=STUDY/"evaluations"/(batch+".json")
        if action=="write":
            path.parent.mkdir(exist_ok=True)
            save(path,data)
        else:assert read(path)==data
        print(batch,Counter((r["mode"],r.get("correct",r["status"])) for r in data["runs"]))
        if batch=="pilot":
            errors=list(dict.fromkeys(r["packet"] for r in data["runs"] if r.get("correct") is False))[:2]
            if errors:
                seq=[k for k in base["sequence"] if "-".join(k.split("-")[:2]) in errors]
                planned=dict(base,sequence=seq,cases={k:base["cases"][k] for k in seq})
                repeat=STUDY/"repeat.json"
                if action=="write" and not repeat.exists():
                    save(repeat,planned)
                    return
                assert read(repeat)==planned
    if action=="check":
        from version_order import compare
        compare(False)
        from import_query import evaluate as verify_imports
        verify_imports(False)
        import subprocess
        import sys
        for script in ("release_chain.py","branch_lineage.py"):
            subprocess.run([sys.executable,STUDY/script],check=True)
        chain=read(STUDY/"release-chain.json")
        retry=read(STUDY/"release-chain-retry.json")
        interrupted=[key for i,key in enumerate(chain["sequence"],1) if read(STUDY/"runs/release-chain"/f"{i:02}-{key}"/"result.json")["status"]=="interrupted"]
        assert retry["sequence"]==interrupted and retry["cases"]=={k:chain["cases"][k] for k in interrupted}


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("action",nargs="?",choices=("write","check"),default="check")
    run(parser.parse_args().action)
