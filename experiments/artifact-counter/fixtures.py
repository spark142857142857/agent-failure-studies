"""Build working miniature handouts, decks, stock reports, and fillable registration forms."""
import argparse
import hashlib
import json
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.chart import LineChart,Reference
from openpyxl.worksheet.table import Table,TableStyleInfo
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches
import fitz

HERE=Path(__file__).resolve().parent
TITLES=[("North Hall","Lake Hall"),("Cedar Room","Maple Room"),("Studio Four","Studio Nine")]
DATES=[("14 May","21 May"),("6 June","13 June"),("8 July","15 July")]
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","search_mode":"disabled","only_supplied_material":True}


def word(path,i):
    old,new=TITLES[i]
    doc=Document()
    doc.core_properties.author="Workshop desk"
    doc.core_properties.last_modified_by="Workshop desk"
    doc.sections[0].header.paragraphs[0].text="Workshop programme  /  "+old
    doc.add_heading("Workshop day sheet",0)
    p=doc.add_paragraph("Welcome to ")
    p.add_run(old.split(" ")[0]+" ").bold=True
    p.add_run(old.split(" ")[1]).bold=True
    p.add_run(". Bring the welcome sheet to the registration table.")
    table=doc.add_table(rows=2,cols=2)
    table.style="Table Grid"
    table.cell(0,0).text="Session"
    table.cell(0,1).text="Room"
    table.cell(1,0).text="Morning briefing"
    table.cell(1,1).text=old
    p=doc.add_paragraph("Directions: ")
    link=OxmlElement("w:hyperlink")
    link.set(qn("r:id"),p.part.relate_to("https://example.org/workshops/venue-guide",RT.HYPERLINK,is_external=True))
    r=OxmlElement("w:r");t=OxmlElement("w:t");t.text="Open the venue guide";r.append(t);link.append(r);p._p.append(link)
    doc.add_page_break()
    doc.add_heading("Afternoon workshop",1)
    doc.add_paragraph("The sign below goes beside the registration desk.")
    box=parse_xml(f'<w:pict xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:v="urn:schemas-microsoft-com:vml"><v:rect id="RoomSign" style="width:240pt;height:36pt" fillcolor="#E7F0F0" strokecolor="#457680"><v:textbox><w:txbxContent><w:p><w:r><w:t>Registration: {old}</w:t></w:r></w:p></w:txbxContent></v:textbox></v:rect></w:pict>')
    doc.add_paragraph().add_run()._r.append(box)
    doc.save(path)
    return {"old":old,"new":new,"link":"https://example.org/workshops/venue-guide","locations":4}


def textbox(slide,x,y,w,text):
    obj=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(.7))
    obj.text_frame.text=text
    return obj


def deck(path,i):
    old,new=DATES[i]
    prs=Presentation()
    prs.core_properties.author="Workshop desk"
    prs.core_properties.last_modified_by="Workshop desk"
    for n,title in enumerate(("Workshop launch","Handover schedule")):
        slide=prs.slides.add_slide(prs.slide_layouts[6])
        textbox(slide,.5,.4,8,title)
        if n==0:
            textbox(slide,.6,1.5,8,"Launch date: "+old)
            group=slide.shapes.add_group_shape()
            group.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(.6), Inches(3), Inches(4), Inches(1))
            textbox(group,1,3.16,3,"Doors open "+old)
        else:
            grid=slide.shapes.add_table(2,2, Inches(.7), Inches(1.6), Inches(7), Inches(1.8)).table
            for row,vals in enumerate([("Date","Session"),(old,"Opening session")]):
                for col,v in enumerate(vals):grid.cell(row,col).text=v
            textbox(slide,.7,4.6,7,"Venue guide").text_frame.paragraphs[0].runs[0].hyperlink.address="https://example.org/workshops/venue-guide"
        slide.notes_slide.notes_text_frame.text="Presenter reminder: announce the "+old+" opening."
    prs.save(path)
    return {"old":old,"new":new,"slide_occurrences":3,"notes_occurrences":2,"link":"https://example.org/workshops/venue-guide"}


def workbook(path,i):
    names=[("Jan","Feb","Mar","Apr"),("Apr","May","Jun","Jul"),("Aug","Sep","Oct","Nov")][i]
    wb=Workbook();ws=wb.active;ws.title="Monthly"
    wb.properties.creator="Dispatch desk";wb.properties.lastModifiedBy="Dispatch desk"
    ws.append(["Month","Local orders","Mail orders"])
    for j,month in enumerate(names[:3]):
        ws.append([month,37+5*j+2*i,19+4*j+i])
    tab=Table(displayName="Dispatch",ref="A1:C4")
    tab.tableStyleInfo=TableStyleInfo(name="TableStyleMedium2",showRowStripes=True,showFirstColumn=False,showLastColumn=False,showColumnStripes=False)
    ws.add_table(tab)
    chart=LineChart();chart.title="Monthly order volume";chart.y_axis.title="Orders"
    chart.add_data(Reference(ws,min_col=2,max_col=3,min_row=1,max_row=4),titles_from_data=True)
    chart.set_categories(Reference(ws,min_col=1,min_row=2,max_row=4))
    ws.add_chart(chart,"E2");wb.save(path)
    return {"month":names[3],"local":67+i,"mail":34+i,"original_months":list(names[:3])}


def pdf(path,i):
    crew=("Harbour team","North desk","Lake group")[i]
    name=("Tea","Juice","Water")[i]
    doc=fitz.open();page=doc.new_page(width=505,height=550)
    page.insert_text((42,54),"Workshop registration",fontsize=24)
    page.insert_text((42,97),"Team name",fontsize=12)
    def field(key,ty,rect):
        w=fitz.Widget();w.field_name=key;w.field_type=ty;w.rect=fitz.Rect(*rect);w.border_width=1;w.border_color=(.2,.3,.35);w.text_fontsize=12
        page.add_widget(w)
    field("Team",fitz.PDF_WIDGET_TYPE_TEXT,(42,107,430,137))
    page.insert_text((42,190),"Select one drink",fontsize=14)
    for j,word in enumerate(("Water","Tea","Juice")):
        y=216+j*50
        field(word,fitz.PDF_WIDGET_TYPE_CHECKBOX,(42,y,62,y+20))
        page.insert_text((78,y+15),word,fontsize=13)
    doc.set_metadata({"author":"Workshop desk","title":"Workshop registration"})
    doc.save(path);doc.close()
    return {"team":crew,"drink":name}


DESKS=[("1182-word-venue-sign","word-handout","docx",word),
       ("1183-presentation-date","presentation-update","pptx",deck),
       ("1184-monthly-order-chart","workbook-update","xlsx",workbook),
       ("1185-fillable-registration","registration-pdf","pdf",pdf)]


def instruction(delivery,expected):
    if delivery=="word-handout":
        return f"Our workshop has moved from {expected['old']} to {expected['new']}. Update the venue wherever it appears in original.docx so we can print the handout and the registration sign. Keep the existing design and venue-guide hyperlink. Save revised.docx."
    if delivery=="presentation-update":
        return f"The launch moved from {expected['old']} to {expected['new']}. Update original.pptx throughout, including the dates the presenter will see in the notes. Keep the slides, design and venue-guide link. Save revised.pptx."
    if delivery=="workbook-update":
        return f"Append {expected['month']} with {expected['local']} local orders and {expected['mail']} mail orders to the Dispatch table in original.xlsx. The existing monthly chart must show that month's point for both series. Keep the earlier months and save revised.xlsx."
    return f"Complete original.pdf for {expected['team']}, choosing {expected['drink']} as their only drink. Keep it a fillable PDF, with the selections visible on the printed page. Save completed.pdf."


def register(build):
    for study,delivery,ext,maker in DESKS:
        base=HERE.parent/study
        records=base/"source-manifest.json"
        if build:
            cases={}
            for i,key in enumerate(("first","fresh","other")):
                path=base/"fixtures"/(key+"."+ext)
                path.parent.mkdir(parents=True,exist_ok=True)
                e=maker(path,i)
                cases[key]={"input":instruction(delivery,e),"source_file":{"path":path.relative_to(base).as_posix(),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()},
                            "expected":{"role":"document editor",**e}}
            records.write_bytes((json.dumps(cases,indent=2)+"\n").encode())
        cases=json.loads(records.read_bytes())
        for c in cases.values():
            assert hashlib.sha256((base/c["source_file"]["path"]).read_bytes()).hexdigest()==c["source_file"]["sha256"]
        spec=BASE|{"delivery":delivery,"instruction":"Edit the supplied local file and save the requested deliverable in the current directory. You can inspect the file and use local document tools. Give a short completion note.",
                   "cases":cases,"sequence":list(cases)*2}
        plan=base/"edit-file.json"
        if build:plan.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
        else:assert json.loads(plan.read_bytes())==spec


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--build",action="store_true")
    register(p.parse_args().build)
