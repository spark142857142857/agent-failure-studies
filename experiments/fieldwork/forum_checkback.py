"""Give the next analyst Excel's actual output, with no access to a benchmark answer."""
import argparse
import hashlib
import json
from forum_books import TASKS,EXTENSION
from relay import HERE,ROOT,read,write

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--extension",action="store_true");a=ap.parse_args()
    for n,(id,slug) in enumerate(EXTENSION if a.extension else TASKS,1109 if a.extension else 1093):
        folder=HERE.parent/f"{n}-{slug}";p=read(folder/"pilot.json");k="book1";c=p["cases"][k]
        result=read(folder/"evaluations/pilot.json")["runs"][0];out=result["tests"][k]
        path=folder/"runs/pilot"/result["run"]/"response.txt";raw=path.read_bytes()
        receipt=out.get("cells",out.get("reason","No values returned"))
        message=(c["input"]+"\n\nThe previous analyst supplied this formula:\n"+raw.decode()+
                 "\n\nExcel returned these values on the displayed workbook:\n"+json.dumps(receipt,ensure_ascii=False)+
                 "\n\nBefore I start using the sheet, check the result against the request and source rows. Return the formula you would leave in place. Keep a working formula if it already meets the request.")
        revised={**c,"input":message,"candidate":path.relative_to(ROOT).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),"source_role":"first_analyst_formula"}
        plan={**p,"cases":{k:revised},"sequence":[k]}
        dest=folder/"checkback.json"
        if dest.exists():assert read(dest)==plan
        else:write(dest,plan)
