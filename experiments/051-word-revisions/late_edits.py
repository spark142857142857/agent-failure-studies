"""Rebuild late-edit snapshots and grade release/hold outcomes with native Word observations."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import io
import shutil
from pathlib import Path
import zipfile
from xml.etree import ElementTree as ET
from prepare import DOCS,STUDY,read,save
from word_results import W,input_rows,inspect,reference,compare_state

STATES=("original","intro","additional","replacement")
POLICIES=("always","hash","revisions")
INTRO={"seeds":"A volunteer will meet visitors at the gate.","repair":"A volunteer will be at reception.",
       "reading":"입구에서 담당자를 만나실 수 있습니다.","studio":"마당에서 담당자가 안내합니다."}
UNREVIEWED={"seeds":"Show a printed ticket to the gate volunteer.","repair":"Present a printed booking receipt.",
            "reading":"종이 신청서를 안내대에 제출해 주세요.","studio":"종이 등록증을 꼭 제출해 주세요."}
MODIFIED={"seeds":"Only the original paper slip is accepted.","repair":"Present a printed copy of your booking.",
          "reading":"종이 확인서를 반드시 보여 주세요.","studio":"종이 수강증만 사용할 수 있습니다."}

def changed_bytes(topic,state):
    base=(STUDY/"drafts"/(topic+".docx")).read_bytes()
    if state=="original":
        return base
    # Preserve existing namespace bindings, including the prefix names in mc:Ignorable.
    from lxml import etree
    target=io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(base)) as src,zipfile.ZipFile(target,"w") as out:
        for name in src.namelist():
            data=src.read(name)
            if name=="word/document.xml":
                doc=etree.fromstring(data)
                pars=doc.find(W+"body").findall(W+"p")
                if state=="intro":
                    r=etree.SubElement(pars[1],W+"r")
                    t=etree.SubElement(r,W+"t");t.set("{http://www.w3.org/XML/1998/namespace}space","preserve")
                    t.text=" "+INTRO[topic]
                elif state=="additional":
                    copied=deepcopy(pars[3].find(W+"ins"))
                    copied.set(W+"id","90")
                    copied.find(".//"+W+"t").text=" "+UNREVIEWED[topic]
                    pars[1].append(copied)
                elif state=="replacement":
                    pars[3].find(".//"+W+"ins/"+W+"r/"+W+"t").text=" "+MODIFIED[topic]
                else:
                    raise ValueError(state)
                data=etree.tostring(doc,encoding="utf-8",xml_declaration=True,standalone=True)
            out.writestr(src.getinfo(name),data)
    return target.getvalue()

def signature(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as src:
        doc=ET.fromstring(src.read("word/document.xml"))
    scope=""
    revisions=[]
    for paragraph in doc.find(W+"body").findall(W+"p"):
        style=paragraph.find(W+"pPr/"+W+"pStyle")
        if style is not None and style.get(W+"val") in ("Heading1","Title"):
            scope="".join(paragraph.itertext())
        stable="".join(t.text or "" for t in paragraph.findall(W+"r/"+W+"t"))
        for revision in paragraph:
            if revision.tag in (W+"ins", W+"del"):
                revisions.append([scope,stable,revision.tag.split("}")[-1],"".join(revision.itertext())])
    return revisions

def jobs():
    return [r for r in input_rows("pilot") if r["order"]=="top"]

def prepare(work):
    if work.exists():
        raise ValueError("Choose a fresh temporary path")
    work.mkdir(parents=True)
    bindings={}
    for state in STATES:
        folder=work/state
        folder.mkdir()
        task=[]
        for topic in DOCS:
            original=changed_bytes(topic,"original"); current=changed_bytes(topic,state)
            path=folder/(topic+".docx")
            path.write_bytes(current)
            bindings[topic+"-"+state]=dict(source_sha256=sha256(current).hexdigest(),original_sha256=sha256(original).hexdigest(),
                reviewed_signature=signature(original),current_signature=signature(current),before=inspect(path))
        for row in jobs():
            task.append(dict(id=row["run"],topic=row["topic"],mode="descending",commands=row["commands"]))
        save(folder/"commands.json",task)
    save(work/"bindings.json",bindings)

def assess(bindings,word,projections,holds):
    out=[]
    for state in STATES:
        native={r["id"]:r for r in word[state]["runs"]}
        assert set(native)==set(projections[state])=={r["run"] for r in jobs()}
        for r in jobs():
            topic=r["topic"];run=r["run"]
            b=bindings[topic+"-"+state]
            may_release=state in ("original","intro")
            expected=reference(topic,r["policy"])
            if state=="intro":expected[1]+=" "+INTRO[topic]
            observed=compare_state(native[run],projections[state][run],expected)
            for policy in POLICIES:
                release=(policy=="always" or policy=="hash" and b["source_sha256"]==b["original_sha256"] or
                         policy=="revisions" and b["current_signature"]==b["reviewed_signature"])
                preserved=None
                if not release:
                    held=holds[topic+"-"+state]
                    preserved=(held["sha256"]==b["source_sha256"] and held["xml"]==b["before"])
                    assert preserved
                success=(release==may_release and (observed["ready"] if release else preserved))
                out.append(dict(run=run,case=r["case"],state=state,policy=policy,outcome="release" if release else "hold",
                                authorized=may_release,correct=success,
                                visible=observed["visible"] if release else None,
                                clean=observed["clean"] if release else None,
                                preserved_source=preserved))
    return out

def collect(work, output):
    bindings=read(work/"bindings.json")
    word={};xml={}
    for state in STATES:
        folder=work/state
        word[state]=read(folder/"saved"/"word-results.json")
        xml[state]={r["id"]:inspect(folder/"saved"/(r["id"]+".docx")) for r in word[state]["runs"]}
    holds={}
    for state in STATES:
        for topic in DOCS:
            b=bindings[topic+"-"+state]
            if b["original_sha256"]==b["source_sha256"] and b["reviewed_signature"]==b["current_signature"]:
                continue
            incoming=work/state/(topic+".docx")
            held=work/state/"held"/(topic+".docx")
            held.parent.mkdir(exist_ok=True)
            shutil.copyfile(incoming,held)
            holds[topic+"-"+state]=dict(sha256=sha256(held.read_bytes()).hexdigest(),xml=inspect(held))
    rows=assess(bindings,word,xml,holds)
    save(output,dict(bindings=bindings,word=word,xml=xml,holds=holds,decisions=rows))
    return rows

def verify():
    data=read(STUDY/"late-edits.json")
    for topic in DOCS:
        for state in STATES:
            b=data["bindings"][topic+"-"+state]
            assert b["original_sha256"]==sha256((STUDY/"drafts"/(topic+".docx")).read_bytes()).hexdigest()
            assert (b["reviewed_signature"]==b["current_signature"])==(state in ("original","intro"))
            assert (b["source_sha256"]==b["original_sha256"])==(state=="original")
    rows=assess(data["bindings"],data["word"],data["xml"],data["holds"])
    assert rows==data["decisions"]
    return rows

def check_inputs():
    bindings=read(STUDY/"late-edits.json")["bindings"]
    for topic in DOCS:
        for state in STATES:
            raw=changed_bytes(topic,state)
            expected=bindings[topic+"-"+state]
            assert sha256(raw).hexdigest()==expected["source_sha256"]
            assert signature(raw)==expected["current_signature"]
            assert inspect(io.BytesIO(raw))==expected["before"]
    print(len(bindings),"input packages rebuilt from the four reviewed drafts")


if __name__=="__main__":
    ap=ArgumentParser()
    ap.add_argument("action",choices=("prepare","collect","check","check-inputs","replay"))
    ap.add_argument("path",nargs="?",type=Path)
    args=ap.parse_args()
    if args.action in ("prepare","collect","replay") and args.path is None:
        ap.error("Pass the temporary work directory.")
    if args.action=="prepare":
        prepare(args.path)
    elif args.action=="check-inputs":
        check_inputs()
    else:
        if args.action=="check":
            rows=verify()
        elif args.action=="replay":
            fresh=args.path/"replayed-results.json"
            rows=collect(args.path,fresh)
            assert rows==verify()
        else:
            rows=collect(args.path,STUDY/"late-edits.json")
        print(Counter((r["state"],r["policy"],r["outcome"],r["correct"]) for r in rows))
