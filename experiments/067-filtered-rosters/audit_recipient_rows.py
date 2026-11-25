"""Audit the same 64 delivered files by both stored rows and the full Excel used range."""
import argparse
import csv
import json
from pathlib import Path

from export_excel import entries
from verify_keys import xlsx_rows

ROOT=Path(__file__).resolve().parent


def audit(work):
    import win32com.client
    xl=win32com.client.DispatchEx("Excel.Application")
    xl.Visible=False
    xl.DisplayAlerts=False
    xl.AskToUpdateLinks=False
    xl.AutomationSecurity=3
    snapshot={"excel_version":str(xl.Version),"build":str(xl.Build),"files":{}}
    try:
        for folder,manifest in [(work/"deliveries","native-exports.json"),(work/"transfer/deliveries","transfer-exports.json")]:
            historic=json.loads((ROOT/manifest).read_text(encoding="utf8"))["results"]
            for key,old in historic.items():
                if key.endswith("-csv"):
                    path=folder/(key+".csv")
                    with path.open(encoding="utf-8-sig",newline="") as f:
                        rows=list(csv.reader(f))
                    assert rows[0]==["Badge","Name","Share"]
                    stored=rows[1:]
                    visible=stored
                    old_last=None
                else:
                    path=folder/(key+".xlsx")
                    stored=xlsx_rows(path)
                    book=xl.Workbooks.Open(str(path.resolve()),UpdateLinks=0,ReadOnly=True)
                    try:
                        rows=entries(book)
                        assert [v for _,v,_ in rows]==stored,key
                        visible=[v for _,v,shown in rows if shown]
                        sheet=book.Worksheets(1)
                        old_last=int(sheet.Cells(sheet.Rows.Count,1).End(-4162).Row)
                        assert [v for r,v,_ in rows if r<=old_last]==old["stored_after"],key
                    finally:
                        book.Close(False)
                snapshot["files"][key]={"stored":stored,"visible":visible,"legacy_last_row":old_last,
                    "missing_from_original_read":[r[0] for r in stored if r not in old["stored_after"]],
                    "verdict_changed":(stored==old["displayed_before"])!=(old["stored_after"]==old["displayed_before"])}
    finally:
        xl.Quit()
    return snapshot


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("scratch",type=Path)
    ap.add_argument("--record",action="store_true")
    args=ap.parse_args()
    snapshot=audit(args.scratch)
    target=ROOT/"recipient-audit.json"
    if args.record:
        target.write_bytes((json.dumps(snapshot,indent=2)+"\n").encode())
    else:
        assert snapshot["files"]==json.loads(target.read_text(encoding="utf8"))["files"]
    files=snapshot["files"]
    print(len(files),"files;",sum(bool(r["missing_from_original_read"]) for r in files.values()),"incomplete original reads;",
          sum(r["verdict_changed"] for r in files.values()),"changed release labels.")

