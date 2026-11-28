"""Use a private Excel process to read the live value and printed cell for every input state."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from register import HERE,studies

sys.path.insert(0,str(HERE.parent/"fieldwork"))
from forum_excel import approve, same, value

EXTRA=("WEEKDAY","ISOWEEKNUM","WEEKNUM","WORKDAY","WORKDAY.INTL","NETWORKDAYS.INTL")
CONTROL={"1179":('=YEAR(A2-WEEKDAY(A2,2)+4)&"-W"&TEXT(ISOWEEKNUM(A2),"00")',"General"),
         "1180":("=WORKDAY(EOMONTH(A2,0)+1,-1,E2:E5)","yyyy-mm-dd"),
         "1181":("=SUM(B2:B6)","[h]:mm")}


def trial(excel,case,formula,format_code):
    approve(formula,["Sheet1"],EXTRA)
    book=excel.Workbooks.Add()
    try:
        ws=book.Worksheets(1);ws.Columns("A:E").ColumnWidth=32
        target=ws.Range(case["cell"])
        original_general=target.NumberFormat
        if case["initial_format"]!="General":
            target.NumberFormat=case["initial_format"]
        target.Formula2=formula
        if format_code:
            target.NumberFormat=original_general if format_code.casefold()=="general" else format_code
        results=[]
        for state in case["states"]:
            # B2 is a target on the date studies and an input on the duration study.
            addresses=("B2:B6",) if case["cell"]=="B8" else ("A2","E2:E5")
            for addr in addresses:ws.Range(addr).ClearContents()
            for addr,number in state["values"].items():ws.Range(addr).Value2=number
            excel.Calculate()
            got=value(target)
            display=str(target.Text)
            results.append({"value":got,"display":display,"correct_value":same(got,state["value"]),
                            "correct_display":display==state["display"]})
        return results
    finally:book.Close(False)


def main():
    import win32com.client
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");args=p.parse_args()
    excel=win32com.client.DispatchEx("Excel.Application")
    try:
        excel.Visible=False;excel.DisplayAlerts=False;excel.AutomationSecurity=3
        for study,spec in studies():
            results=[];folder=HERE.parent/study
            for key,case in spec["cases"].items():
                proof=trial(excel,case["expected"],*CONTROL[study[:4]])
                assert all(r["correct_value"] and r["correct_display"] for r in proof),(study,key,proof)
            for i,key in enumerate(spec["sequence"],1):
                run=folder/"runs/workbook"/f"{i:02}-{key}";raw=(run/"response.txt").read_bytes()
                files={f["path"]:f["content"] for f in json.loads(raw)["files"]}
                cell=json.loads(files["cell.json"])
                measured=trial(excel,spec["cases"][key]["expected"],cell["formula"],cell.get("number_format") or "")
                results.append({"run":run.name,"sha256":hashlib.sha256(raw).hexdigest(),"entry":cell,"states":measured})
            path=folder/"evaluations/workbook.json"
            data={"engine":"Microsoft Excel","version":str(excel.Version),"build":str(excel.Build),"runs":results}
            if args.write:
                path.parent.mkdir(exist_ok=True)
                path.write_bytes((json.dumps(data,indent=2)+"\n").encode())
            else:
                assert json.loads(path.read_bytes())["runs"]==results
            print(study,sum(all(v["correct_value"] and v["correct_display"] for v in r["states"]) for r in results),len(results))
    finally:excel.Quit()


if __name__=="__main__":main()
