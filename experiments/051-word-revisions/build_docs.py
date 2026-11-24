"""Generate one-page tracked-change specimens from the review packet, with fictional authors."""
from datetime import datetime,timezone
import io
from pathlib import Path
import zipfile
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches,Pt,RGBColor
from lxml import etree
from prepare import STUDY, DOCS

W="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DATE="2025-06-01T10:00:00Z"

def canonical_zip(raw, output):
    with zipfile.ZipFile(io.BytesIO(raw)) as src, zipfile.ZipFile(output,"w") as dest:
        for name in sorted(src.namelist()):
            data=src.read(name)
            if name=="word/comments.xml":
                tree=etree.fromstring(data)
                for c in tree.iter(W+"comment"):c.set(W+"date",DATE)
                data=etree.tostring(tree,encoding="utf-8",xml_declaration=True,standalone=True)
            z=zipfile.ZipInfo(name,(2025,6,1,10,0,0))
            z.compress_type=zipfile.ZIP_DEFLATED
            dest.writestr(z,data)

def doc_for(topic, output):
    title,intro,sections=DOCS[topic]
    doc=Document()
    core=doc.core_properties
    core.title=title;core.author="Atlas production desk";core.last_modified_by="Atlas production desk"
    core.created=core.modified=datetime(2025,6,1,10,tzinfo=timezone.utc)
    core.comments=""
    page=doc.sections[0]
    page.top_margin=Inches(.9);page.bottom_margin=Inches(.8)
    page.left_margin=page.right_margin=Inches(.95)
    for name,size in [("Normal",12),("Title",25),("Heading 1",14)]:
        st=doc.styles[name];st.font.name="Arial";st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0)
        st.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"),"Malgun Gothic")
        st.paragraph_format.space_after=Pt(6)
        if name=="Title":
            pr=st.element.get_or_add_pPr()
            for border in pr.findall(qn("w:pBdr")):pr.remove(border)
    doc.add_paragraph(title,"Title")
    p=doc.add_paragraph();anchor=p.add_run(intro)
    doc.add_comment(runs=anchor,text="Internal desk reference ATLAS-REVIEW-"+topic.upper(),author="Desk editor",initials="DE")
    for i,(heading,base,kind,addition) in enumerate(sections,1):
        doc.add_heading(heading,1)
        para=doc.add_paragraph(base)
        node=OxmlElement("w:ins" if kind=="insert" else "w:del")
        node.set(qn("w:id"),str(i*10));node.set(qn("w:author"),"Desk editor");node.set(qn("w:date"),DATE)
        run=OxmlElement("w:r");value=OxmlElement("w:t" if kind=="insert" else "w:delText")
        value.set(qn("xml:space"),"preserve");value.text=" "+addition
        run.append(value);node.append(run);para._p.append(node)
    buf=io.BytesIO();doc.save(buf);canonical_zip(buf.getvalue(),output)
if __name__=="__main__":
    folder=STUDY/"drafts";folder.mkdir(exist_ok=True)
    for topic in DOCS:doc_for(topic,folder/(topic+".docx"))
