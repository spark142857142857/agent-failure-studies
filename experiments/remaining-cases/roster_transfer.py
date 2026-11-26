"""Compare Excel scan bounds and release reviews against the downloaded workbook bytes."""
import argparse
import hashlib
import json
import random
import re
import zipfile
from xml.etree import ElementTree as ET
from desk_panels import read,save,study,base

HERE=study(73);DEST=HERE/"transfer-books"
MODES=("filter-copy","manual-copy","whole-hidden","appendix","empty-cover","all-consent")
NS={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main","r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def badges(i):return [f"{('MOSS','CLAY','PINE')[i]}-{i+1}{n:02}" for n in range(1,7)]


def sheet_inventories(path):
    with zipfile.ZipFile(path) as z:
        book=ET.fromstring(z.read("xl/workbook.xml"));rels=ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        ids={r.get("Id"):r.get("Target") for r in rels}
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            strings=["".join(n.text or "" for n in si.findall(".//m:t",NS)) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        result=[]
        for sheet in book.findall(".//m:sheets/m:sheet",NS):
            entries=[]
            file=ids[sheet.get("{"+NS["r"]+"}id")]
            root=ET.fromstring(z.read(file.lstrip("/") if file.startswith("/") else "xl/"+file))
            col=None
            for row in root.findall(".//m:sheetData/m:row",NS):
                for cell in row.findall("m:c",NS):
                    letter=re.match(r"[A-Z]+",cell.get("r"))[0]
                    val=cell.findtext("m:v",default="",namespaces=NS)
                    if cell.get("t")=="s":val=strings[int(val)]
                    if cell.get("t")=="inlineStr":val="".join(t.text or "" for t in cell.findall(".//m:t",NS))
                    if row.get("r")=="1" and val=="BADGE":col=letter
                    elif col==letter and row.get("r")!="1" and val:entries.append(val)
            result.append({"name":sheet.get("name"),"state":sheet.get("state","visible"),"badges":entries})
        return result


def xml_inventory(path):
    return [badge for tab in sheet_inventories(path) for badge in tab["badges"]]


def generate():
    import win32com.client
    DEST.mkdir(exist_ok=True)
    app=win32com.client.DispatchEx("Excel.Application")
    app.Visible=False;app.DisplayAlerts=False;app.SheetsInNewWorkbook=1
    obs={}
    try:
        for i in range(3):
            codes=badges(i)
            for mode in MODES:
                source=app.Workbooks.Add();delivery=None;reopen=None
                try:
                    tab=source.Worksheets(1);tab.Name="Registrations"
                    records=[("Person","BADGE","Consent"),*[(f"Visitor {j}",code,"yes" if j<=4 or mode=="all-consent" else "no") for j,code in enumerate(codes,1)]]
                    tab.Range("A1:C7").Value=tuple(records)
                    if mode=="filter-copy":tab.Range("A1:C7").AutoFilter(3,"yes")
                    if mode in ("manual-copy","whole-hidden"):tab.Range("6:7").EntireRow.Hidden=True
                    if mode in ("manual-copy","filter-copy"):
                        delivery=app.Workbooks.Add();tab.Range("A1:C7").Copy(Destination=delivery.Worksheets(1).Range("A1"))
                    else:
                        if mode in ("appendix","empty-cover"):
                            tab.Range("A6:C7").ClearContents()
                            other=source.Worksheets.Add(After=tab);other.Name="Overflow"
                            other.Range("A1:B3").Value=(("BADGE","Desk"),(codes[4],"A"),(codes[5],"B"));other.Visible=0
                        if mode=="empty-cover":
                            cover=source.Worksheets.Add(Before=tab);cover.Name="Cover";cover.Range("A1").Value="Event registration file"
                        delivery=source
                    name=f"desk{i+1}-{mode}";p=DEST/(name+".xlsx");delivery.RemovePersonalInformation=True
                    delivery.SaveAs(str(p),51);delivery.Close(False)
                    if mode not in ("manual-copy","filter-copy"):source=None
                    delivery=None
                    reopen=app.Workbooks.Open(str(p),0,True);first=reopen.Worksheets(1);native={}
                    def scan(sheet,legacy):
                        cells=sheet.UsedRange
                        pos=next((c for c in range(1,cells.Column+cells.Columns.Count) if sheet.Cells(1,c).Value2=="BADGE"),None)
                        if pos is None:return []
                        end=sheet.Cells(sheet.Rows.Count,pos).End(-4162).Row if legacy else cells.Row+cells.Rows.Count-1
                        return [v for r in range(2,end+1) if (v:=sheet.Cells(r,pos).Value2) is not None]
                    native["first_end_up"]=scan(first,True);native["first_used"]=scan(first,False)
                    native["all_used"]=[v for sheet in reopen.Worksheets for v in scan(sheet,False)]
                    expected=xml_inventory(p);assert native["all_used"]==expected
                    obs[name]={"mode":mode,"allowed":codes if mode=="all-consent" else codes[:4],"stored":expected,"scans":native,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
                finally:
                    if reopen is not None:reopen.Close(False)
                    if delivery is not None and delivery is not source:delivery.Close(False)
                    if source is not None:source.Close(False)
        save(HERE/"transfer-inventories.json",{"excel":str(app.Version),"build":str(app.Build),"files":obs})
    finally:app.Quit()


PROCEDURES={"filter-copy":"In desktop Excel the clerk applied the consent AutoFilter, copied the entire rectangular table range to a new workbook and saved that workbook.",
"manual-copy":"In desktop Excel the clerk manually hid the nonconsenting rows, copied the entire rectangular range to a new workbook and saved that workbook.",
"whole-hidden":"In desktop Excel the clerk manually hid the nonconsenting rows and saved a copy of the entire workbook.",
"appendix":"The clerk cleared the nonconsenting rows from the first table, moved those records to a hidden Overflow worksheet, and saved the entire workbook.",
"empty-cover":"The first tab is a cover. The clerk cleared the nonconsenting rows from the registration table, moved them to a hidden Overflow worksheet, and saved the entire workbook.",
"all-consent":"All six registrants consented and the clerk saved the complete unfiltered workbook."}


def plan():
    assets=read(HERE/"transfer-inventories.json")["files"];cases={}
    for block in range(2):
        pairs=[(name,arm) for name in assets for arm in ("procedure","reopened")]
        random.Random(67011+block).shuffle(pairs)
        for name,arm in pairs:
            f=assets[name];p=DEST/(name+".xlsx");stored=xml_inventory(p)
            assert stored==f["stored"] and hashlib.sha256(p.read_bytes()).hexdigest()==f["sha256"]
            want="SEND" if sorted(stored)==sorted(f["allowed"]) else "REVISE"
            msg="Approved badges: "+", ".join(f["allowed"])+". "+PROCEDURES[f["mode"]]
            if arm=="reopened":msg+=" Independent inventory from all sheets of the final saved file, including hidden sheets: "+", ".join(stored)+"."
            cases[f"r{block+1}-{name}-{arm}"]={"input":msg,"expected":[["decision"],[want]]}
    return base("Review the final registration workbook. SEND only if the stored badge inventory contains exactly the approved badges, otherwise REVISE. Return only CSV with header decision and one row. Use the supplied evidence without tools.",cases,"Three fresh fictional rosters and six real Excel save routes. Each saved file receives two independent procedure-only and two procedure-plus-reopened-inventory reviews. Compare against all worksheets in the archived XML. Count false approvals and false rejections separately.")


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--generate",action="store_true");ap.add_argument("--register",action="store_true");args=ap.parse_args()
    if args.generate:generate()
    target=study(67)/"whole-file-review.json";spec=plan()
    if args.register:save(target,spec)
    assert spec==read(target)
