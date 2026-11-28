"""Produce an editable workbook from the observed mask and verify its cells in desktop Excel."""
import argparse
import json
from pathlib import Path
from datetime import timedelta
from register import HERE,SERIAL_EPOCH
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment

STUDY=HERE.parent/"1180-monthly-closing-date"
OWNER="Agent Failure Studies"
OUT=STUDY/"example/month-end.xlsx"


def build():
    data=json.loads((STUDY/"evaluations/mask-replay.json").read_bytes())
    states=json.loads((STUDY/"repeat-months.json").read_bytes())["cases"]["same"]["expected"]["states"]
    wb=Workbook()
    wb.properties.creator=OWNER;wb.properties.lastModifiedBy=OWNER
    for j,state in enumerate(states):
        sheet=wb.active if j==0 else wb.create_sheet()
        day=SERIAL_EPOCH+timedelta(days=state["values"]["A2"])
        sheet.title=day.strftime("%B")
        sheet.append(["Reporting date","Submitted closing date","Corrected closing date","Expected date","Office holidays"])
        for cell in sheet[1]:
            cell.font=Font(name="Calibri",bold=True,color="FFFFFF");cell.fill=PatternFill("solid",fgColor="204940")
        for addr,num in state["values"].items():sheet[addr]=SERIAL_EPOCH+timedelta(days=num)
        sheet["B2"]=data["formula"];sheet["C2"]=data["changed_formula"]
        sheet["D2"]=SERIAL_EPOCH+timedelta(days=state["value"])
        for k in ("A2","B2","C2","D2",*[x for x in state["values"] if x.startswith("E")]):sheet[k].number_format="yyyy-mm-dd"
        sheet["A8"]="Monday through Friday";sheet["B8"]="1 = nonworking day";sheet["C8"]="0 = working day"
        for col in "ABCDE":sheet.column_dimensions[col].width=25
        sheet.freeze_panes="A2"
    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)


def verify():
    import win32com.client
    excel=win32com.client.DispatchEx("Excel.Application")
    try:
        excel.Visible=False;excel.DisplayAlerts=False;excel.AutomationSecurity=3
        wb=excel.Workbooks.Open(str(OUT.resolve()),UpdateLinks=0,ReadOnly=True)
        try:
            for sheet in wb.Worksheets:
                excel.Calculate()
                reported,correct,expected=[sheet.Range(cell).Value2 for cell in ("B2","C2","D2")]
                assert reported!=expected and correct==expected
                print(sheet.Name,sheet.Range("B2").Text,sheet.Range("C2").Text)
        finally:wb.Close(False)
    finally:excel.Quit()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--build",action="store_true");a=p.parse_args()
    if a.build:build()
    verify()
