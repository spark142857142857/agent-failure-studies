"""Compare four approval selectors against real Word saves on three new notices."""
import argparse
import hashlib
import shutil
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from desk_panels import study,read,save

HERE=study(51);DEST=HERE/"approval-scope"
NS="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W="{"+NS+"}"
NOTICES=(("Bike store","Loan desk","a digital deposit slip."),("Gallery","Entry desk","a photograph of the pass."),("Tool exchange","Return desk","a scanned loan card."))
STATES=("current","prefix","opposite","twin","moved","context","neighbor")
MODES=("slot","quote","desk_quote","sentence")


def blueprint(i,state):
    title,desk,quote=NOTICES[i]
    lines=[("Before entry","Bring ","a bag."),(desk,"We accept ",quote),("Other desk","Ask for ","an entry stamp.")]
    if state=="prefix":lines.insert(0,("Bulletin","Meet at ","nine."))
    if state=="opposite":lines[1]=(desk,"We accept ","only the original paper record.")
    if state=="twin":lines[2]=("Other desk","We accept ",quote)
    if state=="moved":lines[1]=(desk,"We accept ","only the original paper record.");lines[2]=("Other desk","We accept ",quote)
    if state=="context":lines[1]=(desk,"We no longer accept ",quote)
    return lines


def draft(i,state,path):
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    d=Document();d.core_properties.author="Atlas desk";d.core_properties.last_modified_by="Atlas desk"
    d.add_heading(NOTICES[i][0],0)
    if state=="neighbor":d.add_paragraph("Opening time changed to 09:15.")
    for j,(desk,prefix,quote) in enumerate(blueprint(i,state),1):
        d.add_heading(desk,1);p=d.add_paragraph(prefix)
        ins=OxmlElement("w:ins")
        for k,v in (("id",str(j)),("author","Desk editor"),("date","2025-06-01T10:00:00Z")):ins.set(qn("w:"+k),v)
        run=OxmlElement("w:r");t=OxmlElement("w:t");t.text=quote;run.append(t);ins.append(run);p._p.append(ins)
    d.save(path)


def inspect(path):
    with zipfile.ZipFile(path) as z:
        root=ET.fromstring(z.read("word/document.xml"))
        styles=ET.fromstring(z.read("word/styles.xml"))
    headings={s.get(W+"styleId") for s in styles.findall(W+"style") if (level:=s.find("w:pPr/w:outlineLvl",{"w":NS})) is not None and level.get(W+"val")=="0"}
    pending=[];paragraphs=[];heading=""
    for p in root.findall("w:body/w:p",{"w":NS}):
        text="".join(t.text or "" for t in p.iter(W+"t"));paragraphs.append(text)
        style=p.find("w:pPr/w:pStyle",{"w":NS})
        if style is not None and style.get(W+"val") in headings:heading=text
        for ins in p.iter(W+"ins"):pending.append([heading,"".join(t.text or "" for t in ins.iter(W+"t")),text])
    return pending,paragraphs


def select(rows,i,mode):
    if mode=="slot":return 2
    _,desk,quote=NOTICES[i]
    choices=[idx for idx,(d,q,s) in enumerate(rows,1) if q==quote and (mode=="quote" or d==desk) and (mode!="sentence" or s=="We accept "+quote)]
    return choices[0] if len(choices)==1 else None


def collect(native=False,rescore=False):
    DEST.mkdir(exist_ok=True);word=None;output=[]
    if native:
        import win32com.client
        word=win32com.client.DispatchEx("Word.Application");word.Visible=False;word.DisplayAlerts=0
    try:
        for i in range(3):
            for state in STATES:
                src=DEST/f"d{i+1}-{state}.docx"
                if native:draft(i,state,src)
                before,para=inspect(src)
                assert before==[[d,q,p+q] for d,p,q in blueprint(i,state)]
                wanted=(3 if state=="prefix" else 2) if state in ("prefix","current","twin","neighbor") else None
                for selection in set(select(before,i,mode) for mode in MODES):
                    if native and selection:
                        target=DEST/f"d{i+1}-{state}-accept{selection}.docx"
                        shutil.copyfile(src,target);doc=word.Documents.Open(str(target),False,False,False)
                        try:
                            assert doc.Revisions.Count==len(before)
                            rev=doc.Revisions.Item(selection);assert rev.Range.Text.strip()==before[selection-1][1]
                            rev.Accept();doc.RemovePersonalInformation=True;doc.Save()
                        finally:doc.Close(False)
                        doc=word.Documents.Open(str(target),False,True,False)
                        try:assert doc.Revisions.Count==len(before)-1
                        finally:doc.Close(False)
                for mode in MODES:
                    chosen=select(before,i,mode)
                    target=DEST/f"d{i+1}-{state}-accept{chosen}.docx" if chosen else src
                    pending,text=inspect(target);needed=[r for j,r in enumerate(before,1) if j!=wanted]
                    assert text==para
                    output.append({"notice":i+1,"state":state,"mode":mode,"approved_slot":wanted,"selected":chosen,"matched":pending==needed and chosen==wanted,"file":target.name,"sha256":hashlib.sha256(target.read_bytes()).hexdigest()})
        target=HERE/"approval-scope.json"
        if native:save(target,{"version":str(word.Version),"build":str(word.Build),"runs":output})
        elif rescore:save(target,{**read(target),"runs":output})
        else:assert read(target)["runs"]==output
    finally:
        if word is not None:word.Quit(False)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--generate",action="store_true");p.add_argument("--rescore",action="store_true")
    args=p.parse_args();collect(args.generate,args.rescore)
