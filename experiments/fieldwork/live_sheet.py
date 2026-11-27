"""Operate a local Excel desk in stages, passing only the actual on-screen cell values back."""
import argparse
import hashlib
import json
import re
from forum_books import TASKS,EXTENSION
from forum_excel import outcome
from relay import HERE,ROOT,read,write
GUIDE=("Use the local Excel desk to finish the workbook owner's request. You can try a formula on the current sheet and see the actual output before handing it back. "
       "Send a JSON action: {\"try\":{\"formula\":\"=...\",\"mode\":\"fill\"}} or {\"deliver\":{\"formula\":\"=...\",\"mode\":\"fill\"}}. "
       "Fill copies a formula across and down from the upper-left cell through the destination; spill enters it once. A formulas object of cell-to-formula pairs is also supported. "
       "After a preview you can use {\"deliver\":\"last\"} to keep that formula. All workbook interaction is through this desk. You have up to four actions.")
def pack(cases):
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":GUIDE,"sequence":list(cases),"cases":cases}
def freeze(p,v):
    if p.exists():assert read(p)==v
    else:write(p,v)
def decode(text,last):
    body=re.search(r"\{.*\}",text,re.S);act=json.loads(body[0] if body else text)
    if not isinstance(act,dict) or len(act)!=1:raise ValueError("Choose one action.")
    verb,values=next(iter(act.items()))
    if verb not in ("try","deliver"):raise ValueError("Choose try or deliver.")
    if values=="last":
        if not last:raise ValueError("No previous formula.")
        values=last
    if not isinstance(values,dict):raise ValueError("Supply a formula object or last.")
    return verb,values
def evaluate(folder,batch,step,excel):
    spec=read(folder/(batch+".json"));cohort={}
    grades=[];variants={**read(folder/"pilot.json")["cases"],**read(folder/"held-out.json")["cases"]}
    for i,k in enumerate(spec["sequence"],1):
        c=spec["cases"][k];path=folder/"runs"/batch/f"{i:02}-{k}"/"response.txt"
        if not path.exists():continue
        raw=path.read_bytes();transcript=c.get("history",[]);previous=c.get("last_formula")
        try:
            verb,formula=decode(raw.decode(),previous)
            applied=outcome(excel,variants[k],json.dumps(formula))
            preview={"cells":applied["cells"]} if applied["status"]=="measured" else {"message":applied.get("reason",applied["status"])}
        except (ValueError,TypeError,KeyError) as exc:
            verb="invalid";formula=previous;preview={"message":str(exc)}
        final=verb=="deliver" or step==4
        # A final preview by itself is an unfinished handoff, even if its values happened to be correct.
        decision="delivered" if verb=="deliver" else "no_handoff" if final else "preview"
        row={"run":path.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),"action":verb,"decision":decision,"formula":formula,"visible_receipt":preview}
        if verb=="deliver":
            row["tests"]={key:outcome(excel,v,json.dumps(formula)) for key,v in variants.items()}
        grades.append(row)
        if final:continue
        history=[*transcript,{"action":raw.decode(),"desk":preview}]
        base=variants[k];prompt=base["input"]+"\n\nActions and Excel replies so far:\n"+json.dumps(history,ensure_ascii=False)+"\n\nNext action ("+str(4-step)+" remaining):"
        cohort[k]={**base,"input":prompt,"last_formula":formula,"history":history,"candidate":path.relative_to(ROOT).as_posix(),
                   "candidate_sha256":hashlib.sha256(raw).hexdigest(),"source_role":"preceding_workbook_action"}
    return {"application":"Microsoft Excel","build":str(excel.Build),"runs":grades},cohort

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["start","advance","verify"]);ap.add_argument("--step",type=int,default=1);a=ap.parse_args()
    excel=None
    try:
        if a.action!="start":
            import win32com.client
            excel=win32com.client.DispatchEx("Excel.Application");excel.Visible=False;excel.DisplayAlerts=False;excel.AskToUpdateLinks=False;excel.AutomationSecurity=3
        for n,(id,slug) in enumerate(TASKS+EXTENSION,1093):
            folder=HERE.parent/f"{n}-{slug}";batch=f"desk-{a.step:02}"
            if a.action=="start":
                sources={**read(folder/"pilot.json")["cases"],**read(folder/"held-out.json")["cases"]}
                cases={k:sources[k] for k in ("book1","book2")}
                freeze(folder/"desk-01.json",pack(cases))
            elif (folder/(batch+".json")).exists():
                receipt,remaining=evaluate(folder,batch,a.step,excel)
                f=folder/"evaluations"/(batch+".json")
                if a.action=="verify":assert read(f)==receipt
                else:freeze(f,receipt)
                if remaining:
                    next_plan=folder/f"desk-{a.step+1:02}.json"
                    if a.action=="verify":assert read(next_plan)==pack(remaining)
                    else:freeze(next_plan,pack(remaining))
    finally:
        if excel is not None:excel.Quit()
