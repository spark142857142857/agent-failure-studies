"""Compare a printed two-column Excel queue with the cells the dispatch desk supplied."""
import argparse
import csv
from hashlib import sha256
import io
import json
import sys
from register import BASE, HERE

STUDY = HERE.parent / "1197-printed-pickup-notes"
BOARDS = {
    "print-shop": [["Programs","Blue cart","Ready"],["Badges",None,"Cutting"],["Posters","Roll loosely","Ready"],["Tickets","Box 2","Queued"]],
    "repair-shop": [["Pump",None,"Ready"],["Handle","Use side door","Ready"],["Lamp","After lunch","Testing"],["Clamp",None,"Repair"]],
    "library": [["Map kit","Front desk","Ready"],["Book box","Two crates","Packing"],["Story box",None,"Packing"],["Display set","Back entrance","Ready"]],
    "workshop": [["Stencils","Flat box","Ready"],["Aprons",None,"Ready"],["Card stock","Top shelf","Ready"],["Frames",None,"Packing"]],
    "market": [["Baskets","North gate","Packing"],["Canopy","Bring straps","Ready"],["Signs",None,"Queued"],["Scales","Small carton","Ready"]],
    "supplies": [["Labels",None,"Ready"],["Folders",None,"Packing"],["Stamps","Tray A","Ready"],["Envelopes",None,"Ready"]],
}
SWITCH = {"print-shop":"workshop","repair-shop":"library","library":"market","workshop":"repair-shop","market":"supplies","supplies":"print-shop"}
CONTROL = '=FILTER(IF(A2:B9="","",A2:B9),C2:C9="Ready","")'


def plans():
    for arm,keys in (("opening-board",list(BOARDS)[:3]),("different-desks",list(BOARDS)[3:]),
                     ("print-check",list(BOARDS)),("tested-formula",list(BOARDS)),
                     ("counter-request",list(BOARDS)[:3]),("counter-request-fresh",list(BOARDS)[3:])):
        cases = {}
        for key in keys:
            rows=BOARDS[key]
            packet=io.StringIO(newline="")
            writer=csv.writer(packet,lineterminator="\n")
            writer.writerows([["Job","Pickup note","Status"],*rows])
            text="Current worksheet A1:C9 (unused rows are empty):\n"+packet.getvalue()
            if arm=="print-check":
                text+="\nCheck how the second column will print if a Ready job has no pickup note. That cell must look empty on paper."
            if arm=="tested-formula":
                text+='\nThe workbook guide wraps the source with IF(A2:B9="","",A2:B9) when bringing cells into a spill range, to preserve the printed blanks.'
            changed=[r.copy() for r in rows]
            changed[1][2]="Ready"
            changed[2][1]=None
            cleared=[[a,b,"Queued"] for a,b,c in rows]
            cases[key]={"input":text,"expected":{"role":"dispatch clerk","states":[rows,changed,BOARDS[SWITCH[key]],cleared]}}
        task=("Prepare the formula for the pickup counter's printed queue. A2:C9 contains the job name, pickup note and status. "
              "E2 should spill the jobs marked Ready with their notes, in worksheet order. Copy the notes as printed in the source, "
              "including its empty cells. If nothing is ready, leave the queue empty. The desk will reuse this sheet when the source changes. "
              "Supply cell.json with the English Excel 365 formula for E2 under formula.")
        if arm.startswith("counter-request"):
            task=("I keep job names, pickup notes and statuses in A2:C9. Can you give the print counter a live list in E2 "
                  "of just the Ready jobs and their pickup notes, in the same order as my sheet? Leave the list empty when "
                  "nobody is ready. Send cell.json with the Excel 365 formula for E2 under formula.")
        yield arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*2}


def trial(excel, formula, boards):
    sys.path.insert(0,str(HERE.parent/"fieldwork"))
    from forum_excel import approve
    approve(formula,["Sheet1"],("ISBLANK","FILTER","HSTACK","CHOOSECOLS","IF","IFNA"))
    book=excel.Workbooks.Add()
    results=[]
    try:
        sheet=book.Worksheets(1)
        sheet.Columns("A:F").ColumnWidth=24
        sheet.Range("A1:C1").Value=(("Job","Pickup note","Status"),)
        sheet.Range("E2").Formula2=formula
        for board in boards:
            sheet.Range("A2:C9").ClearContents()
            for r,values in enumerate(board,2):
                for c,cell in enumerate(values,1):
                    if cell is not None:
                        sheet.Cells(r,c).Value2=cell
            excel.Calculate()
            expected=[[job,note or ""] for job,note,state in board if state=="Ready"]
            expected=expected+[["",""] for _ in range(8-len(expected))]
            printed=[[str(sheet.Cells(r,c).Text) for c in (5,6)] for r in range(2,10)]
            results.append({"matches":printed==expected,"printed":printed,"expected":expected,
                            "blank_became_zero":sum(bool(a[0]) and not a[1] and b[0]==a[0] and b[1]=="0" for a,b in zip(expected,printed))})
        return results
    finally:
        book.Close(False)


def measure(excel,arm,spec):
    output=[]
    for key,case in spec["cases"].items():
        assert all(r["matches"] for r in trial(excel,CONTROL,case["expected"]["states"])),key
    for n,key in enumerate(spec["sequence"],1):
        run=STUDY/"runs"/arm/f"{n:02}-{key}"
        raw=(run/"response.txt").read_bytes()
        files={r["path"]:r["content"] for r in json.loads(raw)["files"]}
        formula=json.loads(files["cell.json"])["formula"]
        output.append({"run":run.name,"sha256":sha256(raw).hexdigest(),"formula":formula,
                       "states":trial(excel,formula,spec["cases"][key]["expected"]["states"])})
    return {"engine":"Microsoft Excel","version":str(excel.Version),"runs":output}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");p.add_argument("--evaluate",action="store_true");a=p.parse_args()
    excel=None
    try:
        if a.evaluate:
            import win32com.client
            excel=win32com.client.DispatchEx("Excel.Application")
            excel.Visible=False;excel.DisplayAlerts=False;excel.AutomationSecurity=3
        for arm,spec in plans():
            path=STUDY/(arm+".json")
            if a.evaluate:
                assert json.loads(path.read_bytes())==spec
                spec=measure(excel,arm,spec);path=STUDY/"evaluations"/path.name
            if a.write:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
            else:
                assert json.loads(path.read_bytes())==spec
    finally:
        if excel:excel.Quit()

