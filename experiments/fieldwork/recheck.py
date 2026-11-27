"""Prepare blind, source-facing reviews of prior successful table checks."""
import hashlib
import json
from pathlib import Path
import sys
from relay import HERE,ROOT,read,write
sys.path.insert(0,str(ROOT))
from experiments.extension.recipes import execute

def jobs():
    for first,last,num,slug in ((201,400,1061,"audit-table-answers"),(401,600,1062,"audit-saved-reports")):
        group=[]
        for n in range(first,last+1):
            folder,=HERE.parent.glob(f"{n}-*")
            original=read(folder/"pilot.json")
            evidence=folder/"runs/pilot/01-desk"
            if read(evidence/"result.json")["status"]!="completed":evidence=folder/"runs/recovery/01-desk"
            r=read(evidence/"result.json")
            if r["status"]!="completed" or not all(r["checks"].values()):continue
            source=original["cases"]["desk"];path=evidence/"response.txt";raw=path.read_bytes()
            reply=raw.decode()
            if n<=400:
                material=source["input"]+"\nAnswer that was delivered: "+reply
                goal=("Decide whether the table supports the delivered answer to this question. "
                      "Allow equivalent wording and reasonable singular answers. Check the requested unit, ties, missing data, boundaries and totals only when they matter.")
            else:
                e=source["expected"];table=e["table"];recipe=json.loads(reply)
                values=execute(recipe,table,table["rows"])
                material=source["input"]+"\nSaved report definition: "+reply+"\nActual output on the shown table: "+json.dumps(values,ensure_ascii=False)
                goal=("Decide whether the actual output answers the report request on the shown table. "
                      "Field and filter IDs are zero-based. 'none' lists matches, 'count' counts records, other aggregates work on field values. "
                      "If the displayed answer is fine but the expression could break on an ordinary update, use FRAGILE and give one concrete plausible update. "
                      "A strange hypothetical or mere preference for another query is not a failure.")
            instruction=("You are checking a completed desk reply against its source. You have no official answer key. "+goal+
                         " Return one JSON object with verdict (SUPPORTED, WRONG, AMBIGUOUS or FRAGILE), observed (the actual value), "
                         "supported (value or null), and evidence (one short row-level reason). Use WRONG only for a present, demonstrable discrepancy. No tools.")
            key=f"task{n}"
            case={"input":material,"instruction_override":instruction,"expected":{"role":"independent semantic review"},
                  "candidate":path.relative_to(ROOT).as_posix(),"candidate_sha256":hashlib.sha256(raw).hexdigest(),
                  "source_role":"previously_delivered_answer"}
            group.append((key,case))
        for i in range(0,len(group),40):
            cases=dict(group[i:i+40]);p=HERE.parent/f"{num}-{slug}"/f"panel-{i//40+1:02}.json"
            yield p,{"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":"Review against the displayed source.",
                     "sequence":list(cases),"cases":cases,"design":"All first completed prior replies agreeing with their registered checker; previously flagged tasks excluded. One source-facing review per archived answer. A review is not a verdict on the author until the cited rows are checked."}

if __name__=="__main__":
    for p,data in jobs():
        if "--write" in sys.argv and not p.exists():write(p,data)
        else:assert read(p)==data
