"""Create balanced workday blocks for the full 100-receipt test partition."""
import random
from source import STUDY,read,save
FIELDS=("total","cash","change")
def build(records):
    rng=random.Random(411204)
    keys=sorted(records)
    rng.shuffle(keys)
    cases={}
    seq=[]
    for pos in range(0,len(keys),10):
        block=[]
        for receipt in keys[pos:pos+10]:
            r=records[receipt]
            rows=[["field","amount"]]
            for field in FIELDS:
                rows.extend([field,value] for value in (r["expected"][field] or ["NOT_PRINTED"]))
            for mode in ("scan","transcript"):
                key=receipt+"-"+mode
                inp="Post the grand total, cash tendered and change from this Indonesian receipt excerpt. Fields are total, cash, change. Subtotal, tax, discount, service fees and noncash payments are distinct."
                case=dict(input=inp,expected=rows)
                if mode=="scan":case["images"]={r["path"]:r["sha256"]}
                else:case["input"]+="\nTranscribed receipt rows:\n"+("\n".join(r["text"]) or "(no printed amounts in this excerpt)")
                cases[key]=case
                block.append(key)
        rng.shuffle(block)
        seq+=block
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",
                instruction="Return CSV with header field,amount. Copy printed monetary numbers, omit currency prefixes and spaces, keep numeric punctuation, and quote CSV cells containing commas. Use NOT_PRINTED for a field absent in the excerpt. Include all printed entries of a requested field, including repetitions. Do not infer amounts arithmetically. No tools.",cases=cases,sequence=seq)
if __name__=="__main__":
    save(STUDY/"pilot.json",build(read(STUDY/"source-records.json")))
