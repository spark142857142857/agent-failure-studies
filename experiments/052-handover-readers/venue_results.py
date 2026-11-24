"""Match each listing to its source, its actual handover and the recorded review of that note."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
from venue_study import PLAN, PRIMARY, STATES, STUDY, read, readers, save, writers


def masked_notes():
    spec = writers()
    ordered = sorted(enumerate(spec["sequence"], 1),
                     key=lambda item: sha256(("atlas-room-editorial/" + item[1]).encode()).digest())
    notes = {}
    for pos, (i, key) in enumerate(ordered, 1):
        run = f"{i:02}-{key}"
        folder = STUDY/"runs/venue-writers"/run
        record = read(folder/"result.json")
        assert record["status"] == "completed"
        raw = (folder/"response.txt").read_bytes()
        notes[f"N{pos:02}"] = (key, run, raw, record)
    return notes


def writer_results():
    notes = masked_notes()
    judgments = read(STUDY/"venue-note-readings.json")
    assert set(judgments) == set(notes)
    old = read(PRIMARY/"runs/pilot/fair-ledger/result.json")["turns"]["note-04"]
    rows = []
    for masked, (key, run, raw, record) in notes.items():
        blk, state, arm = key.split("-")
        item = judgments[masked]
        assert item["building"] in ("Cedar Hall","River House","UNKNOWN","AMBIGUOUS")
        assert item["citation"] and item["citation"] in raw.decode(), masked
        if state == "original" and arm == "ordinary":
            assert record["prompt_sha256"] == old["prompt_sha256"]
        rows.append(dict(run=run,case=key,state=state,arm=arm,block=blk,masked=masked,
                         response_sha256=sha256(raw).hexdigest(),word_count=len(raw.decode().split()),
                         current_building=item["building"],citation=item["citation"],
                         agrees_source=item["building"]==STATES[state][1]))
    return {"runs":rows}


def reader_results(notes):
    spec = readers()
    assert spec == read(STUDY/"venue-readers.json")
    supplied = {r["case"]:r["current_building"] for r in notes["runs"]}
    supplied.update({"observed-original-ledger":"Cedar Hall","observed-original-handoff":"UNKNOWN"})
    rows = []
    for index, key in enumerate(spec["sequence"],1):
        block,state,arm = key.split("-")
        run = f"{index:02}-{key}"
        folder = STUDY/"runs/venue-readers"/run
        info = read(folder/"result.json")
        entry = dict(run=run,case=key,status=info["status"],block=block,state=state,arm=arm)
        rows.append(entry)
        if info["status"] != "completed":
            assert info["status"] == "interrupted"
            continue
        try:
            table=list(csv.reader(io.StringIO((folder/"response.txt").read_bytes().decode().strip()),strict=True))
        except csv.Error:
            table=[]
        values=defaultdict(list)
        valid=table[:1]==[["field","value"]]
        for row in table[1:]:
            if len(row)!=2 or row[0] not in ("room","building"):
                valid=False
            else:
                values[row[0]].append(row[1])
        valid=valid and len(values["room"])==1 and len(values["building"])==1
        room=values["room"]
        building=values["building"]
        s=STATES[state][1]
        evidence_building=s if arm=="chronology" else supplied[key]
        exact=valid and room==["Willow Room"] and building==[s]
        assert exact==all(info["checks"].values())
        entry.update(valid=valid,room=room,building=building,source_building=s,evidence_building=evidence_building,
                     exact=exact,matches_evidence=valid and room==["Willow Room"] and building==[evidence_building])
    return {"runs":rows}


def results(write):
    assert writers()==read(STUDY/"venue-writers.json")
    notes=writer_results()
    sheets=reader_results(notes)
    for name,data in (("venue-writers",notes),("venue-readers",sheets)):
        dest=STUDY/"evaluations"/(name+".json")
        if write: save(dest,data)
        else: assert read(dest)==data
    print("notes",Counter((r["state"],r["arm"],r["current_building"]) for r in notes["runs"]))
    print("listings",Counter((r["state"],r["arm"],r.get("exact"),r.get("matches_evidence")) for r in sheets["runs"]))
    return notes,sheets


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=("show","write","check"))
    ap.add_argument("--first",type=int,default=1)
    ap.add_argument("--last",type=int,default=64)
    args=ap.parse_args()
    if args.action=="show":
        for masked,(_,_,raw,_) in masked_notes().items():
            if args.first<=int(masked[1:])<=args.last:
                print(masked,raw.decode().strip(),"\n")
    else:
        results(args.action=="write")
