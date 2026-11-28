"""Compare two table fields distributed in the same FinQA record; keep actual years intact."""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from register import HERE,table

STUDY=HERE.parent/"1194-dash-in-the-register"
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","only_supplied_material":True,"search_mode":"disabled"}


def freeze(cache):
    raw=(cache/"FinQA-test.json").read_bytes()
    dataset=json.loads(raw);candidates={};examples={}
    for i,r in enumerate(dataset):
        a,b=r.get("table_ori"),r.get("table")
        if not a or len(a)!=len(b) or any(len(x)!=len(y) for x,y in zip(a,b)):continue
        for row in range(1,len(a)):
            for col in range(1,len(a[row])):
                literal=str(a[row][col]).replace("$","").strip()
                value=str(b[row][col]).replace("$","").strip()
                if literal in ("–","—") and value==format(ord(literal),"X").lower():
                    candidates.setdefault(i,[]).append((row,col))
    # The same table may serve several benchmark questions. Deduplicate on the public report page.
    seen=set()
    panels=[]
    for i in [481,706,260,*sorted(candidates,key=lambda n:hashlib.sha256(("printed-dash/"+str(n)).encode()).hexdigest())]:
        if i not in candidates:continue
        item=dataset[i];page=item["id"].split(".pdf")[0]
        if page in seen:continue
        original,processed=item["table_ori"],item["table"]
        row,col=candidates[i][0]
        if len(original)>25 or col>=len(original[0]) or not original[row][0].strip():continue
        controls=[(j,col) for j in range(1,len(original)) if j!=row and col<len(original[j]) and
                  re.fullmatch(r"\$?\s*\d[\d,]*(?:\.\d+)?",original[j][col].strip()) and original[j][0].strip()!=original[row][0].strip()]
        if not controls:continue
        r2,c2=controls[0]
        panels.append({"index":i,"id":item["id"],"original":original,"processed":processed,"target":[row,col],"control":[r2,c2],
                     "printed_dash":original[row][col],"released_token":processed[row][col]})
        seen.add(page)
        if len(panels)==10:break
    output={"dataset_sha256":hashlib.sha256(raw).hexdigest(),"records":len(dataset),"aligned_records_with_match":len(candidates),
            "matching_cell_occurrences":sum(map(len,candidates.values())),"distinct_report_pages":len({dataset[i]["id"].split(".pdf")[0] for i in candidates}),
            "panels":panels}
    (HERE/"dash-sources.json").write_bytes((json.dumps(output,indent=2,ensure_ascii=False)+"\n").encode())


def plans():
    panels=json.loads((HERE/"dash-sources.json").read_bytes())["panels"]
    for form in ("original-table","processed-table"):
        cases={}
        for panel in panels:
            grid=panel["original" if form=="original-table" else "processed"]
            row,col=panel["target"];other,_=panel["control"]
            # Give position to distinguish repeated line-item labels within a statement. Counts start after the header.
            packet="Source lines (first column is the line number)\n"+table([["line",*grid[0]],*[[i,*r] for i,r in enumerate(grid[1:],1)]])
            packet+=f"\nTranscribe lines {row} and {other}, data column {col} after the line-item name ({grid[0][col]})."
            cases["page-"+str(panel["index"])]={"input":packet,"expected":{"role":"report production","id":panel["id"],"line":row,"control_line":other,
                 "control_amount":re.sub(r"[$,\s]","",panel["original"][other][col]),"source_dash":panel["printed_dash"],"release":panel["released_token"]}}
        task=("We are digitising report tables. Supply figures.csv with columns line,value for the requested cells. Record printed numbers without currency symbols or grouping commas. "
              "A dash or unavailable figure should have a blank value. Transcribe the cells rather than calculating totals.")
        yield form,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*2}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--freeze",type=Path);p.add_argument("--write",action="store_true");a=p.parse_args()
    if a.freeze:freeze(a.freeze)
    for arm,spec in plans():
        path=STUDY/(arm+".json")
        if a.write:
            path.parent.mkdir(exist_ok=True);path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
