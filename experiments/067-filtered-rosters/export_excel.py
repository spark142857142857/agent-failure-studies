"""Observe four desktop-Excel delivery routes in an isolated, disposable Excel instance."""
import argparse
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ROUTES=("workbook","csv","copy","visible")


def entries(book):
    sheet=book.Worksheets(1)
    used=sheet.UsedRange
    last=used.Row+used.Rows.Count-1
    records=[]
    for r in range(2,last+1):
        badge=sheet.Cells(r,1).Value2
        if badge is None or badge=="":
            continue
        values=[badge,sheet.Cells(r,2).Value2,sheet.Cells(r,3).Value2]
        records.append((r,["" if value is None else str(value) for value in values],not sheet.Rows(r).Hidden))
    return records


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("work",type=Path,help="Scratch directory containing source/*.xlsx built from rosters.json")
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--rosters",type=Path,default=ROOT/"rosters.json")
    ap.add_argument("--observations",type=Path,help="New observation file, or an independent comparison file")
    ap.add_argument("--recipient-view",action="store_true",help="Also enumerate the visible registrations on reopening")
    args=ap.parse_args()
    if args.record and args.observations is None:
        ap.error("--record needs an output path for the corrected observer")
    import win32com.client
    rosters=json.loads(args.rosters.read_text(encoding="utf8"))
    dest=args.work.resolve()/"deliveries"
    dest.mkdir(exist_ok=True)
    excel=win32com.client.DispatchEx("Excel.Application")
    excel.Visible=False
    excel.DisplayAlerts=False
    excel.AskToUpdateLinks=False
    excel.AutomationSecurity=3
    out={"excel_version":str(excel.Version),"build":str(excel.Build),"results":{}}
    try:
        for name,roster in rosters.items():
            for view in ("filter","hidden"):
                for route in ROUTES:
                    key=f"{name}-{view}-{route}"
                    book=excel.Workbooks.Open(str((args.work/"source"/(name+".xlsx")).resolve()),UpdateLinks=0,ReadOnly=True)
                    target=None
                    ext=".csv" if route=="csv" else ".xlsx"
                    path=dest/(key+ext)
                    try:
                        assert [v for _,v,_ in entries(book)]==roster
                        sheet=book.Worksheets(1)
                        area=sheet.Range(f"A1:C{len(roster)+1}")
                        if view=="filter":
                            area.AutoFilter(Field=3,Criteria1="Yes")
                        else:
                            for i,row in enumerate(roster,2):
                                if row[2]=="No":
                                    sheet.Rows(i).Hidden=True
                        visible=[row for i,row in enumerate(roster,2) if not sheet.Rows(i).Hidden]
                        assert visible==[row for row in roster if row[2]=="Yes"]
                        if route=="workbook":
                            book.SaveCopyAs(str(path))
                        elif route=="csv":
                            book.SaveAs(str(path),FileFormat=62)
                        else:
                            target=excel.Workbooks.Add(-4167)
                            selection=area.SpecialCells(12) if route=="visible" else area
                            selection.Copy(Destination=target.Worksheets(1).Range("A1"))
                            target.SaveAs(str(path),FileFormat=51)
                    finally:
                        if target is not None:
                            target.Close(False)
                        book.Close(False)
                    if route=="csv":
                        with path.open(encoding="utf-8-sig",newline="") as f:
                            parsed=list(csv.reader(f))
                        assert parsed[0]==["Badge","Name","Share"]
                        stored=parsed[1:]
                        recipient_visible=stored
                    else:
                        reopened=excel.Workbooks.Open(str(path),UpdateLinks=0,ReadOnly=True)
                        try:
                            complete=entries(reopened)
                            stored=[v for _,v,_ in complete]
                            recipient_visible=[v for _,v,visible_now in complete if visible_now]
                        finally:
                            reopened.Close(False)
                    out["results"][key]={"displayed_before":visible,"stored_after":stored}
                    if args.recipient_view:
                        out["results"][key]["visible_after"]=recipient_visible
    finally:
        excel.Quit()
    path=args.observations
    if args.record:
        path.write_bytes((json.dumps(out,indent=2)+"\n").encode())
    elif path:
        assert out["results"]==json.loads(path.read_text(encoding="utf8"))["results"]
    else:
        audit=json.loads((ROOT/"recipient-audit.json").read_text(encoding="utf8"))["files"]
        for key,observed in out["results"].items():
            assert observed["stored_after"]==audit[key]["stored"]
            if args.recipient_view:
                assert observed["visible_after"]==audit[key]["visible"]
    print(out["excel_version"],out["build"],len(out["results"]),"reopened exports")


if __name__=="__main__":
    main()
