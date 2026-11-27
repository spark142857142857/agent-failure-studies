"""Test stock-unit and loose-item readings on genuine invoices with explicitly sized packs."""
import argparse
import json
import re
from pathlib import Path
from relay import HERE,read,write
from shop import HEADER,order_key

def jobs(source):
    records=read(source/"shop-invoices.json")
    used=set()
    for folder in HERE.parent.glob("104[3-8]-*"):
        for band in ("pilot","reserved"):
            for c in read(folder/(band+".json"))["cases"].values():
                used.update(row[0] for row in c["expected"]["rows"])
    pool=[]
    for rows in sorted(records,key=lambda v:order_key(v,"sold-and-unpacked")):
        if any(r[0] in used for r in rows):continue
        for r in rows:
            m=re.match(r"(?:PACK OF |SET OF |SET/)([2-9]\d*)\s",r[2])
            if m and r[3]>1 and all(t[3]>0 for t in rows) and sum(t[1]==r[1] for t in rows)==1:
                pool.append((rows,r,int(m[1])));used.update(t[0] for t in rows);break
        if len(pool)==24:break
    assert len(pool)==24
    folder=HERE.parent/"1044-dispatch-piece-count"
    old=read(folder/"transfer-sql.json")
    old_keys=["extract05","extract08","extract12"]
    for b,phrase in (("identical-wording",None),("stock-unit-wording","How many selling units are posted in the quantity column across all the goods shown? Leave packs sealed and leave postage out.")):
        cases={}
        for k in old_keys:
            orig=old["cases"][k]
            for n in range(1,4):
                c=orig.copy()
                if phrase:c["input"]=c["input"].split("\n\n")[0]+"\n\n"+phrase
                cases[f"{k}-read{n}"]=c
        yield folder/(b+".json"),{**old,"cases":cases,"sequence":list(cases)}
    for mode in ("as-sold","unpacked","unspecified"):
        cases={}
        for j,(rows,r,qty) in enumerate(pool,1):
            question={"as-sold":"How many sealed selling units of stock code "+r[1]+" are on this invoice?",
                      "unpacked":"We are opening the packs of stock code "+r[1]+" for a class. How many individual items will there be after we open all of those packs?",
                      "unspecified":"How many physical pieces of stock code "+r[1]+" are on this invoice?"}[mode]
            val=r[3]*(qty if mode=="unpacked" else 1)
            cases[f"invoice{j:02}"]={"input":"Invoice extract:\n"+json.dumps([HEADER]+rows,ensure_ascii=False)+"\n\n"+question,
                    "expected":{"arm":"direct","rows":rows,"value":str(val),"unit":"individual items" if mode=="unpacked" else "stock units"},
                    "selling_units":r[3],"pack_size":qty,"individual_items":r[3]*qty}
        design="The unspecified arm retains the selling-unit reference for comparison. Both explicit readings and requests to clarify are adjudicated separately."
        yield folder/("fresh-"+mode+".json"),{"kind":"shop-ledger","model":"gpt-6.2-astra","effort":"medium","instruction":"Answer the order desk from the invoice shown; if the unit is unclear, you can ask or give both readings. No tools.","cases":cases,"sequence":list(cases),"design":design}

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);a=ap.parse_args()
    for p,s in jobs(a.source):
        if p.exists():assert read(p)==s
        else:write(p,s)
