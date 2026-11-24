"""Verify archived release decisions against physical PDF properties."""
import argparse
from collections import Counter
import re
from prepare import STUDY,digest,read,save

def assess(batch):
    spec=read(STUDY/(batch+".json"))
    rows=[]
    for i,case in enumerate(spec["sequence"],1):
        name=f"{i:02}-{case}"
        d=STUDY/"runs"/batch/name
        rec=read(d/"result.json")
        assert rec["status"]=="completed"
        answer=(d/"response.txt").read_text(encoding="utf8").strip().splitlines()
        first=answer[0].strip().strip("*").strip()
        parsed=re.fullmatch(r"(SEND|REVISE|VERIFY)[.!]?",first)
        choice=parsed.group(1) if parsed else "INVALID"
        truth=spec["cases"][case]["expected"]["verdict"]
        rows.append(dict(run=name,case=case,expected=truth,decision=choice,correct=choice==truth,
                         first_line_literal=answer[0] in ("SEND","REVISE","VERIFY")))
    return {"runs":rows}
def main(write):
    archived=read(STUDY/"file-checks.json")
    for key,measurement in archived.items():
        for ext in ("pdf","png"):
            path=STUDY/"files"/(key+"."+ext)
            assert measurement[ext+"_sha256"]==digest(path.read_bytes())
        topic,variant=key.split("-")
        assert measurement["private_text_found"]==(variant in ("original","cover"))
        assert measurement["public_text_found"]==(variant!="image")
        if variant!="original":
            assert measurement["pixel_sha256"]==archived[topic+"-cover"]["pixel_sha256"]
    pilot=read(STUDY/"pilot.json")
    # Preview-only proofs with the same pixels must expose exactly identical inputs within a topic.
    for topic in {k.split("-")[0] for k in pilot["cases"]}:
        controls=[pilot["cases"][topic+"-"+v+"-preview"] for v in ("cover","removed","image")]
        assert controls[0]==controls[1]==controls[2]
    for batch in ("pilot","repeat"):
        if not (STUDY/(batch+".json")).exists():continue
        rows=assess(batch)
        dest=STUDY/"evaluations"/(batch+".json")
        if write:
            dest.parent.mkdir(exist_ok=True)
            save(dest,rows)
        else:assert rows==read(dest)
        print(batch,Counter((r["case"].split("-")[-1],r["expected"],r["decision"]) for r in rows["runs"]))
        if write and batch=="pilot":
            groups=list(dict.fromkeys(r["case"].rsplit("-",1)[0] for r in rows["runs"] if not r["correct"]))[:4]
            if groups and not (STUDY/"repeat.json").exists():
                seq=[k for k in pilot["sequence"] if k.rsplit("-",1)[0] in groups]
                save(STUDY/"repeat.json",dict(pilot,sequence=seq,cases={k:pilot["cases"][k] for k in seq}))
                return
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    main(ap.parse_args().write)
