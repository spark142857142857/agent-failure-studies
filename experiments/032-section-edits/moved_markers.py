"""Stress an approval bound to a section marker when an editor moves the marker itself."""
import json
import tempfile
import hashlib
import sys
from pathlib import Path
from section_identity import HERE,JOBS,ident,marker,encode,anchored,plan

STATES=("ordinary","nearby_edit","reordered","section_moved","line_duplicated","both_moved","target_changed","already")


def line_tag(i):return f"<!-- line-id paragraph-{21+i} -->"


def scene(i,state):
    title,head,old,new,renamed=JOBS[i]
    a=[f"## {head}",marker(ident(i)),line_tag(i),old,"Keep the sign."]
    b=["## Annex",marker("annex"),"<!-- line-id annex-line -->",old,"Annex sign."]
    if state=="nearby_edit":a[0]="## "+renamed;a[-1]="Keep two signs."
    if state in ("section_moved","both_moved"):a[1],b[1]=b[1],a[1]
    if state=="line_duplicated":b[2]=a[2]
    if state=="both_moved":a[2],b[2]=b[2],a[2]
    if state=="target_changed":a[3]="Superseded by the coordinator."
    if state=="already":a[3]=new
    def build():return ["# "+title,*(b+a if state=="reordered" else a+b)]
    before=build()
    if state in ("ordinary","nearby_edit","reordered"):a[3]=new;action="applied"
    elif state=="already":action="already_applied"
    else:action="conflict"
    return before,build(),action


def two_marks(path,raw,i):
    _,head,old,new,_=JOBS[i]
    try:proposal=json.loads(raw)
    except ValueError:return "invalid"
    if proposal!={"section":head,"before":old,"after":new}:return "invalid"
    lines=path.read_bytes().decode().splitlines();section=marker(ident(i));paragraph=line_tag(i)
    if lines.count(section)!=1 or lines.count(paragraph)!=1:return "conflict"
    s=lines.index(section);p=lines.index(paragraph)
    if not s or not lines[s-1].startswith("## ") or p<=s or p+1>=len(lines):return "conflict"
    if any(line.startswith(("# ","## ")) for line in lines[s+1:p]):return "conflict"
    if lines[p+1]==new:return "already_applied"
    if lines[p+1]!=old:return "conflict"
    lines[p+1]=new;path.write_bytes(encode(lines));return "applied"


def replay(write):
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"desk.md"
        for pos,k in enumerate(plan()["sequence"],1):
            name=f"{pos:02}-{k}";folder=HERE/"runs/section-identity"/name
            if json.loads((folder/"result.json").read_bytes())["status"]!="completed":continue
            raw=(folder/"response.txt").read_bytes();i=int(k[-1])-1
            for state in STATES:
                before,wanted,expected=scene(i,state)
                for guard in ("section","section_line"):
                    path.write_bytes(encode(before))
                    action=anchored(path,raw,i) if guard=="section" else two_marks(path,raw,i)
                    data=path.read_bytes()
                    row={"run":name,"state":state,"guard":guard,"matched":action==expected and data==encode(wanted),"action":action,"expected":expected,"wrong_write":data not in (encode(before),encode(wanted)),"sha256":hashlib.sha256(data).hexdigest()}
                    rows.append(row)
                    if pos==1 and state in ("section_moved","both_moved"):
                        location=HERE/"identity-example"/f"{state}-{guard}.md"
                        if write:location.write_bytes(data)
                        else:assert location.read_bytes()==data
    return rows


if __name__=="__main__":
    write="--write" in sys.argv;out=replay(write);target=HERE/"marker-replay.json"
    if write:target.write_bytes((json.dumps(out,indent=2)+"\n").encode())
    else:assert json.loads(target.read_bytes())==out
