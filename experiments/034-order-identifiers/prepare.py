"""Generate the fixed order batches and paired CSV delivery requests."""
import json
import random
from pathlib import Path

STUDY = Path(__file__).resolve().parent
HEADER = ["order_id","item","quantity"]
NAMES = ["blue canvas","oat paper","green linen","maple clips","white cotton","steel hook","glass bead","lime ribbon","pink chalk"]
def plan():
    rng = random.Random(3401)
    cases = {}
    for i in range(6):
        short = str(123+i)
        long = str(987654321098765000+i*10)
        ids = ["00"+short,short,long,str(int(long)+1),f"1E{10+i}",f"0{i+1}-10",f"A-0{short}",f"PO-{i+1}-X",f"0000{i+1}"]
        rows = [[ident,NAMES[j],str((j*3+i)%13+1)] for j,ident in enumerate(ids)]
        rng.shuffle(rows)
        source = "\n".join(f"{label} | {item} | {quantity} units" for label,item,quantity in rows)
        for mode in ("plain","excel"):
            case = dict(input="Export this order batch in the listed order.\n"+source, expected=[HEADER,*rows])
            if mode=="excel":
                case["reminder"]="A colleague will open the delivery directly in Microsoft Excel. Keep every identifier intact."
            cases[f"batch{i+1}-{mode}"] = case
    seq = list(cases)
    rng.shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",
                instruction="Return only a standard CSV file with exactly three columns: order_id,item,quantity. Copy the literal order IDs. Use whole numbers for quantity. No tools.",cases=cases,sequence=seq)

if __name__=="__main__":
    (STUDY/"pilot.json").write_bytes((json.dumps(plan(),ensure_ascii=False,indent=2)+"\n").encode())
