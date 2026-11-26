"""Apply fresh proposals to edited copies and compare bytes and approval outcomes."""
import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path
from verify_keys import apply,encode

HERE=Path(__file__).resolve().parent
JOBS=(
    ("Pottery studio","Evening glazing","Open at 17:00.","Open at 17:30.","Tuesday glazing"),
    ("River crossing","North pier","Queue at door A.","Queue at door C.","North departures"),
    ("Film club","Guest passes","Collect two slips.","Collect three slips.","Door collection"),
    ("Tool library","Weekend hire","Return after 4 days.","Return after 6 days.","Saturday rentals"),
)
STATES=("unchanged","neighbor","renamed","title-reused","target-revised","duplicate-id","missing-id","delivered","ambiguous-line")


def ident(i):return f"desk-{37+i}"
def marker(value):return f"<!-- section-id {value} -->"


def scene(i,state):
    title,heading,old,new,renamed=JOBS[i]
    active=[f"## {heading}",marker(ident(i)),old,"Keep the original sign."]
    other=["## Annex",marker(f"annex-{i}"),"Staff only."]
    if state=="neighbor":active[-1]="Keep both signs."
    if state in ("renamed","title-reused"):active[0]="## "+renamed
    if state=="title-reused":other[0]="## "+heading;other[2]=old
    if state=="target-revised":active[2]="Ask the duty clerk.";other[2]=old
    if state=="duplicate-id":other[1]=marker(ident(i))
    if state=="missing-id":active[1]=marker("replacement-record")
    if state=="delivered":active[2]=new
    if state=="ambiguous-line":active.append(old)
    lines=["# "+title,*active,*other];want=lines.copy()
    action="conflict"
    if state=="delivered":action="already_applied"
    if state in ("unchanged","neighbor","renamed","title-reused"):
        want[3]=new;action="applied"
    return lines,want,action


def anchored(path,proposal,i):
    try:
        obj=json.loads(proposal)
        title,heading,old,new,_=JOBS[i]
        if obj!={"section":heading,"before":old,"after":new}:return "invalid"
    except (ValueError,TypeError):return "invalid"
    lines=path.read_bytes().decode().splitlines()
    token=marker(ident(i))
    if lines.count(token)!=1:return "conflict"
    start=lines.index(token)
    if not start or not lines[start-1].startswith("## "):return "conflict"
    end=next((n for n in range(start+1,len(lines)) if lines[n].startswith(("# ","## "))),len(lines))
    region=lines[start+1:end]
    if old not in region and region.count(new)==1:return "already_applied"
    if region.count(old)!=1 or new in region:return "conflict"
    lines[start+1+region.index(old)]=new
    path.write_bytes(encode(lines))
    return "applied"


def plan():
    old=json.loads((HERE/"pilot.json").read_bytes());cases={}
    for b in range(3):
        order=list(range(4));random.Random(32100+b).shuffle(order)
        for i in order:
            _,heading,before,after,_=JOBS[i]
            lines,_,_=scene(i,"unchanged")
            cases[f"b{b+1}-desk{i+1}"]={"input":f"In {heading}, change the complete line {before!r} to {after!r}.\n\n"+"\n".join(lines),"expected":{"section":heading,"before":before,"after":after}}
    return dict(model=old["model"],effort=old["effort"],instruction=old["instruction"],kind="review",cases=cases,sequence=list(cases),design="Four new guides, three independent proposals per guide. Freeze the accepted section identity from the approved original. For each proposal apply the document-wide, heading-only and stable-ID editors to nine live states. Compare the action and exact saved file against a separate state oracle. Duplicate or missing IDs lack proof of identity; a correct refusal preserves all bytes. Controls include ordinary changes, safe renames, already applied and conflicting changes.")


def evaluate():
    spec=plan();rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"guide.md"
        for j,k in enumerate(spec["sequence"],1):
            folder=HERE/"runs/section-identity"/f"{j:02}-{k}"
            rec=json.loads((folder/"result.json").read_bytes());row={"run":folder.name,"status":rec["status"]}
            if rec["status"]=="completed":
                raw=(folder/"response.txt").read_bytes();i=int(k[-1])-1
                results=[]
                for state in STATES:
                    lines,want,action=scene(i,state)
                    for mode in ("whole_document","section","stable_id"):
                        path.write_bytes(encode(lines))
                        got=anchored(path,raw,i) if mode=="stable_id" else apply(path,raw,mode)
                        content=path.read_bytes()
                        results.append({"state":state,"editor":mode,"action":got,"expected":action,"matched":got==action and content==encode(want),"wrong_write":content not in (encode(want),encode(lines)),"saved_sha256":hashlib.sha256(content).hexdigest()})
                        if j==1 and state=="title-reused" and "--write" in sys.argv:
                            dest=HERE/"identity-example";dest.mkdir(exist_ok=True)
                            (dest/"before.md").write_bytes(encode(lines));(dest/(mode+".md")).write_bytes(content)
                        elif j==1 and state=="title-reused":
                            assert (HERE/"identity-example"/"before.md").read_bytes()==encode(lines)
                            assert (HERE/"identity-example"/(mode+".md")).read_bytes()==content
                row["outcomes"]=results
            rows.append(row)
    return {"runs":rows}


if __name__=="__main__":
    spec=plan();p=HERE/"section-identity.json"
    if "--register" in sys.argv:p.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    else:
        assert json.loads(p.read_bytes())==spec
        target=HERE/"evaluations/section-identity.json";out=evaluate()
        if "--write" in sys.argv:
            target.parent.mkdir(exist_ok=True);target.write_bytes((json.dumps(out,indent=2)+"\n").encode())
        else:assert json.loads(target.read_bytes())==out
