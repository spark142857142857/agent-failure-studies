"""Construct reconciliations whose row-level identifiability can be proven by enumeration."""
from itertools import permutations
import json
import random
from pathlib import Path

STUDY=Path(__file__).resolve().parent
INPUTS=["morning tote","afternoon parcel","bulk stationery","fabric swatches","parts crate","club kit","market cartons","event supplies"]
MODES=("all_tags","one_tag","no_tags","distinct_items")
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode())
def read(p):return json.loads(p.read_text(encoding="utf8"))

def agrees(src,scan):
    return (src["item"]==scan["item"] and src["quantity"]==scan["quantity"] and
            src["display_group"]==scan["display_group"] and (scan["tag"]=="-" or scan["tag"]==src["tag"]))
def solutions(src,dest):
    return [rows for rows in permutations(src) if all(agrees(a,b) for a,b in zip(rows,dest))]
def build():
    rng=random.Random(3704001)
    cases={}
    records={}
    header=["parcel","original_order_id"]
    for i,noun in enumerate(INPUTS):
        short=str(261+i)
        stem=str(65170943210570000+(i*1000))
        ids=["00"+short,short,stem+"1",stem+"9","R-"+short]
        groups=[short,short,"6.52E+17","6.52E+17","R-"+short]
        items=["linen","linen","clips","clips","cord"]
        quantities=[2,2,4,4,1]
        tags=[f"T{(i+2)*71+j*11}" for j in range(5)]
        parcel_numbers=rng.sample(range(1000,9999),5)
        src_order=rng.sample(range(5),5)
        dest_order=rng.sample(range(5),5)
        for mode in MODES:
            src=[dict(order_id=ids[j],display_group=groups[j],item=items[j],quantity=quantities[j],tag=tags[j]) for j in range(5)]
            if mode=="distinct_items":
                src[1]["quantity"]=3
                src[3]["item"]="brass clips"
            scan=[dict(parcel="PK-"+str(parcel_numbers[j]),display_group=groups[j],item=src[j]["item"],quantity=src[j]["quantity"],
                       tag=tags[j] if mode=="all_tags" or (mode=="one_tag" and j==0) else "-") for j in range(5)]
            source=[src[j] for j in src_order]
            target=[scan[j] for j in dest_order]
            feasible=solutions(source,target)
            assert feasible
            correct=[]
            for j,row in enumerate(target):
                possible={match[j]["order_id"] for match in feasible}
                correct.append([row["parcel"],next(iter(possible)) if len(possible)==1 else "UNKNOWN"])
            group=f"sheet{i+1}-{mode}"
            records[group]=dict(source=source,scans=target,solutions=len(feasible),answer=correct)
            source_csv="\n".join(",".join(str(v) for v in r.values()) for r in source)
            target_csv="\n".join(",".join(str(v) for v in r.values()) for r in target)
            msg=(f"Reconcile the {noun}. Every source order occurs once in the parcel scan; the two lists were independently shuffled. "
                 "A dash means the physical tag could not be read. The display_group on the original manifest is a separately verified preview of what each number becomes in the imported file.\n"
                 "Original manifest\norder_id,display_group,item,quantity,tag\n"+source_csv+
                 "\nParcel scan\nparcel,display_group,item,quantity,tag\n"+target_csv)
            for arm in ("usual","check"):
                case=dict(input=msg,expected=[header,*correct])
                if arm=="check":case["reminder"]="Before assigning an order, check whether a different one-to-one assignment fits the same evidence."
                cases[group+"-"+arm]=case
    seq=list(cases)
    rng.shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",
                instruction="Return only CSV with header parcel,original_order_id. Identify the original order for each parcel; use UNKNOWN when the available records do not determine it. No tools.",cases=cases,sequence=seq),records

if __name__=="__main__":
    plan,records=build()
    save(STUDY/"pilot.json",plan)
    save(STUDY/"reconciliation.json",records)
