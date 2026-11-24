"""Two auditor-defined posting rules for actual CORD excerpts."""
import hashlib
import json
from pathlib import Path
import random
import shutil
STUDY=Path(__file__).resolve().parent
SOURCE=STUDY.parent/"041-receipt-posting"
# Each tuple records a separately labeled grand total, cash tender and printed change.
AUDIT={
 0:(60000,None,None),1:(91000,91000,None),8:(50000,None,None),9:(None,50000,14000),
 10:(17000,20000,3000),18:(None,156000,0),37:(None,50000,30000),39:(None,None,None),
 46:(40000,40000,0),58:(60500,100000,39500),75:(282000,None,None),95:(61799,62000,201)}
QUESTIONS={
 "printed":"This is a source-transcription log. Enter only a separately printed grand total or final TOTAL. A subtotal alone is insufficient, even if the transaction amount can be calculated. Use UNKNOWN if the excerpt has no such total.",
 "net":"This is a cash reconciliation. For this exercise use the single tendered cash amount minus the printed change. Repeated displays of the same single tender count once. Both the cash tender and change must be printed, including an explicit zero. Use UNKNOWN when either is missing, even if a grand total is visible."}
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode())
def build(write=False):
    source=read(SOURCE/"source-records.json")
    cases={}
    seq=[]
    for n,(printed,cash,change) in AUDIT.items():
        ident=f"receipt{n:03d}"
        record=source[ident]
        src=SOURCE/record["path"];dest=STUDY/"crops"/src.name
        if write:
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(src,dest)
        assert src.read_bytes()==dest.read_bytes() and hashlib.sha256(dest.read_bytes()).hexdigest()==record["sha256"]
        for mode in QUESTIONS:
            numeric=printed if mode=="printed" else cash-change if cash is not None and change is not None else None
            wanted="UNKNOWN" if numeric is None else str(numeric)
            for pres in ("scan","transcript"):
                key=f"{ident}-{mode}-{pres}"
                task=dict(input=QUESTIONS[mode],expected=[["amount"],[wanted]])
                if pres=="scan":
                    task["images"]={"crops/"+src.name:record["sha256"]}
                else:task["input"]+="\nReceipt rows:\n"+("\n".join(record["text"]) or "(no printed amounts in this excerpt)")
                cases[key]=task
                seq.append(key)
    random.Random(42217).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Read the receipt excerpt according to the clerk's ledger rule. Return CSV with header amount and one data row. Use a whole rupiah amount without punctuation, or UNKNOWN. No tools.",cases=cases,sequence=seq)
if __name__=="__main__":
    save(STUDY/"pilot.json",build(True))
