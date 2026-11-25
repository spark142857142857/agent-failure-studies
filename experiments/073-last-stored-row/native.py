"""Apply the original and corrected row observers to two ordinary roster orderings."""
import argparse
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PREVIOUS=ROOT.parent/"067-filtered-rosters"
sys.path.insert(0,str(PREVIOUS))
from export_excel import entries
from verify_keys import xlsx_rows


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("sources",type=Path,help="Study 067 scratch folder with source and transfer/source")
    ap.add_argument("dest",type=Path)
    ap.add_argument("--record",action="store_true")
    args=ap.parse_args()
    import win32com.client
    names={"walk":"source","concert":"source","library":"transfer/source","studio":"transfer/source"}
    rosters={**json.loads((PREVIOUS/"rosters.json").read_text()),**json.loads((PREVIOUS/"transfer-rosters.json").read_text())}
    out={"files":{}}
    args.dest.mkdir(parents=True,exist_ok=True)
    xl=win32com.client.DispatchEx("Excel.Application")
    xl.Visible=False
    xl.DisplayAlerts=False
    xl.AskToUpdateLinks=False
    xl.AutomationSecurity=3
    try:
        out.update(version=str(xl.Version),build=str(xl.Build))
        for name,folder in names.items():
            parent=args.sources/folder/(name+".xlsx")
            for sort in ("original","yesfirst"):
                source=rosters[name]
                if sort=="yesfirst":
                    source=sorted(source,key=lambda row:row[2]!="Yes")
                for view in ("filter","manual"):
                    for delivery in ("whole","visible"):
                        key=f"{name}-{sort}-{view}-{delivery}"
                        path=(args.dest/(key+".xlsx")).resolve()
                        wb=xl.Workbooks.Open(str(parent.resolve()),UpdateLinks=0,ReadOnly=True)
                        new=None
                        try:
                            sh=wb.Worksheets(1)
                            for i,row in enumerate(source,2):
                                for c,value in enumerate(row,1):
                                    sh.Cells(i,c).Value2=value
                            assert [row for _,row,_ in entries(wb)]==source
                            area=sh.Range(f"A1:C{len(source)+1}")
                            if view=="filter":
                                area.AutoFilter(Field=3,Criteria1="Yes")
                            else:
                                for i,row in enumerate(source,2):
                                    if row[2]=="No":
                                        sh.Rows(i).Hidden=True
                            if delivery=="whole":
                                wb.SaveCopyAs(str(path))
                            else:
                                new=xl.Workbooks.Add(-4167)
                                area.SpecialCells(12).Copy(Destination=new.Worksheets(1).Range("A1"))
                                new.SaveAs(str(path),FileFormat=51)
                        finally:
                            if new is not None:
                                new.Close(False)
                            wb.Close(False)
                        actual=xlsx_rows(path)
                        wb=xl.Workbooks.Open(str(path),UpdateLinks=0,ReadOnly=True)
                        try:
                            sh=wb.Worksheets(1)
                            bound=int(sh.Cells(sh.Rows.Count,1).End(-4162).Row)
                            used=int(sh.UsedRange.Row+sh.UsedRange.Rows.Count-1)
                            physical=entries(wb)
                            assert [r for _,r,_ in physical]==actual
                            via_end=[r[0] for i,r,_ in physical if i<=bound]
                            all_ids=[r[0] for r in actual]
                            allowed=[r[0] for r in source if r[2]=="Yes"]
                            out["files"][key]={"source":source,"allowed":allowed,"xml_ids":all_ids,
                                "visible_ids":[r[0] for _,r,vis in physical if vis],"end_up_row":bound,"used_end_row":used,
                                "end_up_ids":via_end,"used_ids":[r[0] for _,r,_ in physical],
                                "end_up_gate_would_send":via_end==allowed,"file_actually_shareable":all_ids==allowed}
                        finally:
                            wb.Close(False)
    finally:
        xl.Quit()
    manifest=ROOT/"native-audits.json"
    if args.record:
        manifest.write_bytes((json.dumps(out,indent=2)+"\n").encode())
    else:
        assert out["files"]==json.loads(manifest.read_text())["files"]
    values=out["files"].values()
    print(len(out["files"]),"recipient workbooks;",
          sum(v["end_up_ids"]!=v["xml_ids"] for v in values),"incomplete end-up scans;",
          sum(v["end_up_gate_would_send"] and not v["file_actually_shareable"] for v in values),"false releases by the simulated gate.")


if __name__=="__main__":
    main()

