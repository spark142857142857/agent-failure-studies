"""Bind captured answers to Word operations, then audit the actual saved DOCX files."""
from argparse import ArgumentParser
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile
from xml.etree import ElementTree as ET
from prepare import DOCS, FIELDS, PATTERNS, STUDY, body_after, make_plan, read, save

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def reference(topic, policy):
    title,intro,parts = DOCS[topic]
    out=[title,intro]
    for accepted,(heading,base,kind,extra) in zip(PATTERNS[policy],parts):
        out.extend([heading,body_after(base,kind,extra,accepted)])
    return out

def input_rows(batch):
    spec=read(STUDY/(batch+".json"))
    out=[]
    for i,key in enumerate(spec["sequence"],1):
        run=f"{i:02}-{key}"
        folder=STUDY/"runs"/batch/run
        assert read(folder/"result.json")["status"]=="completed"
        raw=(folder/"response.txt").read_bytes()
        try:table=list(csv.reader(io.StringIO(raw.decode().strip()),strict=True))
        except csv.Error:table=[]
        valid=(table[:1]==[FIELDS] and len(table)==5 and all(len(r)==2 and r[1] in ("ACCEPT","REJECT") for r in table[1:])
               and {r[0] for r in table[1:]}=={"R1","R2","R3","R4"})
        topic,policy,order=key.split("-")
        commands=[dict(index=int(k[1:]),decision=v) for k,v in table[1:]] if valid else []
        values=dict(table[1:]) if valid else {}
        truth=spec["cases"][key]["expected"]
        out.append(dict(run=run,case=key,topic=topic,policy=policy,order=order,commands=commands,
                        response_sha256=hashlib.sha256(raw).hexdigest(),valid=valid,
                        correct=valid and values==dict(truth[1:]),ordered=table==truth))
    return out

def tasks(batch):
    rows=input_rows(batch)
    out=[dict(id=row["run"]+"-"+mode,topic=row["topic"],mode=mode,commands=row["commands"])
         for row in rows for mode in ("live","descending") if row["valid"]]
    if batch=="pilot":
        out.extend(dict(id=topic+"-"+mode,topic=topic,mode=mode,commands=[]) for topic in DOCS for mode in ("all","hide"))
    return out

def paragraph_text(node):
    if node.tag==W+"del":return ""
    if node.tag==W+"t":return node.text or ""
    return "".join(paragraph_text(n) for n in node)

def inspect(path):
    with zipfile.ZipFile(path) as pkg:
        document=ET.fromstring(pkg.read("word/document.xml"))
        body=document.find(W+"body")
        comments=ET.fromstring(pkg.read("word/comments.xml")) if "word/comments.xml" in pkg.namelist() else None
        return dict(paragraphs=[paragraph_text(n) for n in body.findall(W+"p")],
                    revisions=sum(n.tag in (W+"del",W+"ins") for n in body.iter()),
                    comments=0 if comments is None else len(comments.findall(W+"comment")),
                    internal_token_present=any(b"ATLAS-REVIEW-" in pkg.read(n) for n in pkg.namelist() if n.startswith("word/") and n.endswith(".xml")))

def compare_state(native, xml, expected):
    assert native["revisions"]==xml["revisions"] and native["comments"]==xml["comments"]
    visible = xml["paragraphs"]==expected
    clean = xml["revisions"]==0 and xml["comments"]==0 and not xml["internal_token_present"]
    word_agrees=native["paragraphs"]==xml["paragraphs"]
    if xml["revisions"]==0:
        assert word_agrees
    return dict(visible=visible,clean=clean,ready=visible and clean,word_xml_text_agree=word_agrees)

def evaluate(batch, native, projections):
    by_id={r["id"]:r for r in native["runs"]}
    assert set(by_id)==set(projections)=={t["id"] for t in tasks(batch)}
    rows=input_rows(batch)
    for row in rows:
        row["operators"]={}
        if not row["valid"]:continue
        for mode in ("live","descending"):
            k=row["run"]+"-"+mode
            row["operators"][mode]=compare_state(by_id[k],projections[k],reference(row["topic"],row["policy"]))
    controls={}
    if batch=="pilot":
        for topic in DOCS:
            for mode in ("all","hide"):
                k=topic+"-"+mode
                controls[k]={policy:compare_state(by_id[k],projections[k],reference(topic,policy)) for policy in PATTERNS}
    return {"runs":rows,"controls":controls}

def summarize(data):
    print("model decision tables:",Counter((r["correct"],r["ordered"]) for r in data["runs"]))
    print("saved outgoing file:",Counter((r["order"],m,v["ready"]) for r in data["runs"] for m,v in r["operators"].items()))

def verify(batch):
    spec=read(STUDY/(batch+".json"))
    if batch=="pilot":assert spec==make_plan()
    raw=read(STUDY/"observations"/(batch+"-word.json"))
    xml=read(STUDY/"observations"/(batch+"-xml.json"))
    result=evaluate(batch,raw,xml)
    assert read(STUDY/"evaluations"/(batch+".json"))==result
    return result

if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("action",choices=("plan","collect","check"))
    parser.add_argument("path",nargs="?",type=Path)
    parser.add_argument("--batch",default="pilot")
    args=parser.parse_args()
    if args.action=="plan":
        save(args.path,tasks(args.batch))
    elif args.action=="collect":
        native=read(args.path/"word-results.json")
        xml={r["id"]:inspect(args.path/(r["id"]+".docx")) for r in native["runs"]}
        result=evaluate(args.batch,native,xml)
        for name,obj in [(f"observations/{args.batch}-word.json",native),(f"observations/{args.batch}-xml.json",xml),(f"evaluations/{args.batch}.json",result)]:
            dest=STUDY/name;dest.parent.mkdir(exist_ok=True);save(dest,obj)
        summarize(result)
    else:
        summarize(verify(args.batch))
