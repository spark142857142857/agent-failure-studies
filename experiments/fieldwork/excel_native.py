"""Evaluate local-only formulas on disposable copies in a separate hidden Excel process."""
import argparse
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path
from relay import HERE,read,write

SAFE_FUNCS=set("""SUBTOTAL AGGREGATE SUM SUMPRODUCT SUMIF SUMIFS COUNT COUNTIF COUNTIFS COUNTA COUNTBLANK AVERAGE AVERAGEIF AVERAGEIFS
IF IFS IFERROR IFNA AND OR NOT ISNUMBER ISTEXT ISBLANK ISERROR EXACT LEN LEFT RIGHT MID FIND SEARCH TRIM UPPER LOWER TEXT VALUE NUMBERVALUE
FILTER UNIQUE MAXIFS MINIFS MAX MIN XLOOKUP LOOKUP VLOOKUP MATCH XMATCH INDEX LET SUMSQ ROW ROWS COLUMN COLUMNS OFFSET SORT SORTBY ROUND
ROUNDDOWN ROUNDUP INT ABS CHOOSE CHOOSECOLS TAKE DROP FREQUENCY TRANSPOSE N DATE YEAR MONTH DAY MOD IFNA SEQUENCE SMALL LARGE ISNA
BYROW LAMBDA MAP REDUCE TOCOL FALSE TRUE CONCAT TEXTJOIN FLOOR CEILING""".split())
CONTROLS=[
 "=SUBTOTAL(109,Jobs[Amount])",
 "=SUMPRODUCT(--EXACT(Jobs[SKU],B4),Jobs[Units])",
 '=IF(COUNTIF(Jobs[Ticket],B4)=0,"CHECK",XLOOKUP(1,(Jobs[Ticket]=B4)*(Jobs[Updated]=MAXIFS(Jobs[Updated],Jobs[Ticket],B4)),Jobs[Status]))',
 '=IFERROR(SUMPRODUCT(Jobs[Rating],Jobs[Responses])/SUMPRODUCT(--ISNUMBER(Jobs[Rating]),Jobs[Responses]),"")',
 '=COUNTIFS(Jobs[BookedAt],">="&B4,Jobs[BookedAt],"<"&B4+1,Jobs[Status],"CONFIRMED")',
 '=B5-SUMIFS(Jobs[Paid],Jobs[Invoice],B4,Jobs[State],"SETTLED")',
 '=IFERROR(ROWS(UNIQUE(FILTER(Jobs[Household],(Jobs[Session]=B4)*(Jobs[RSVP]="YES")*(Jobs[Household]<>"")))),0)',
 '=IF(COUNTIFS(Jobs[Item],B4,Jobs[FromDate],"<="&B5)=0,"CHECK",XLOOKUP(1,(Jobs[Item]=B4)*(Jobs[FromDate]=MAXIFS(Jobs[FromDate],Jobs[Item],B4,Jobs[FromDate],"<="&B5)),Jobs[Rate]))'
]

def extract(text,headers):
    candidates=re.findall(r"```(?:excel|xlsx|formula)?\s*\n(.*?)\n```",text,re.S|re.I)
    if not candidates:
        candidates=re.findall(r"`(=[^`\n]+)`",text) or [x.strip() for x in text.splitlines() if x.lstrip().startswith("=")]
    if len(candidates)!=1:return None
    f=candidates[0].strip().replace("\r","").replace("\n"," ")
    if not f.startswith("=") or len(f)>3000:return None
    bare=re.sub(r'"(?:[^"]|"")*"','""',f)
    if re.search(r"[|\\:]{2}|https?[:/]|[|\\]",bare,re.I):return None
    if any(s.strip("'").lower() not in ("summary","ledger") for s in re.findall(r"([\w.']+)!",bare)):return None
    functions={k.upper() for k in re.findall(r"(?<![.\w])([A-Za-z_][A-Za-z_0-9.]*)\s*\(",bare)}
    if functions-SAFE_FUNCS:return None
    fields=re.findall(r"\[([^\[\]]+)\]",bare)
    if any(k.lstrip("@") not in headers and k not in ("#All","#Data","#Headers","#This Row","#Totals") for k in fields):return None
    return f

def put(cell,value):
    if value is None or value=="":cell.ClearContents()
    elif isinstance(value,str):
        cell.NumberFormat="@";cell.Value2=value
    else:
        cell.Value2=float(value)

def apply_state(book,e,state):
    ledger=book.Worksheets("Ledger");summary=book.Worksheets("Summary");table=ledger.ListObjects("Jobs")
    if ledger.FilterMode:ledger.ShowAllData()
    ledger.Rows("2:64").Hidden=False
    old=table.DataBodyRange
    if old is not None:old.ClearContents()
    rows=state["rows"];end=chr(64+len(e["headers"]))
    table.Resize(ledger.Range("A1:"+end+str(len(rows)+1)))
    for i,row in enumerate(rows,2):
        for j,value in enumerate(row,1):put(ledger.Cells(i,j),value)
    put(summary.Range("B4"),state["parameter"]);put(summary.Range("B5"),state["second_parameter"])
    if state["filter"]:
        table.Range.AutoFilter(1,state["filter"])
        for j in state["hide_indices"]:ledger.Rows(j+2).Hidden=True
    # Confirm text codes survived Excel's input layer; the formula is not blamed for damaged input.
    if e["headers"][0]=="SKU":
        for i,r in enumerate(rows,2):assert ledger.Cells(i,1).Value2==r[0]
        assert summary.Range("B4").Value2==state["parameter"]
    return summary.Range("B2")

def equivalent(actual,expected):
    if isinstance(expected,(int,float)):return type(actual) in (int,float) and abs(actual-expected)<.000001
    return ("" if actual is None else str(actual))==expected

def measure(excel,template,e,f):
    reports={}
    with tempfile.TemporaryDirectory(prefix="atlas-excel-") as temp:
        path=Path(temp)/"desk.xlsx";shutil.copyfile(template,path)
        book=excel.Workbooks.Open(str(path),UpdateLinks=0,ReadOnly=True)
        try:
            base=apply_state(book,e,e["base"])
            try:base.Formula2=f
            except Exception as exc:return {"entry_error":type(exc).__name__}
            for state in ("base","updated"):
                if state=="updated":base=apply_state(book,e,e["updated"])
                excel.Calculate()
                val=base.Value2
                if str(base.Text).startswith("#"):val=str(base.Text)
                reports[state]={"value":val,"matches":equivalent(val,e[state]["expected"])}
        finally:book.Close(False)
    return reports

def main():
    import win32com.client
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["controls","collect"]);ap.add_argument("--source");args=ap.parse_args()
    excel=win32com.client.DispatchEx("Excel.Application")
    try:
        excel.Visible=False;excel.DisplayAlerts=False;excel.AskToUpdateLinks=False;excel.AutomationSecurity=3
        for folder in sorted(HERE.parent.glob("107[2-9]-*")):
            n=int(folder.name.split("-")[0])-1072
            if args.source and folder.name.split("-")[0] not in args.source.split(","):continue
            counts=[]
            if args.action=="controls":
                for band in ("pilot","reserved"):
                    for key,c in read(folder/(band+".json"))["cases"].items():
                        result=measure(excel,folder/"template.xlsx",c["expected"],CONTROLS[n])
                        if not all(v.get("matches") for v in result.values() if isinstance(v,dict)) or "entry_error" in result:
                            raise ValueError((folder.name,key,result,c["expected"]["base"]["expected"],c["expected"]["updated"]["expected"]))
                        counts.append(key)
            else:
                for group in sorted((folder/"runs").iterdir()):
                    spec=read(folder/(group.name+".json"));items=[]
                    for path in sorted(group.glob("*/result.json")):
                        r=read(path)
                        if r["status"]!="completed":continue
                        e=spec["cases"][r["case"]]["expected"];raw=(path.parent/"response.txt").read_bytes();f=extract(raw.decode(),e["headers"])
                        measured=measure(excel,folder/"template.xlsx",e,f) if f else {"not_entered":"Formula could not be uniquely extracted or was outside the local allowlist"}
                        items.append({"run":path.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),"formula":f,"evaluation":measured})
                    write(folder/"evaluations"/(group.name+".json"),{"excel_version":str(excel.Version),"excel_build":str(excel.Build),"runs":items})
            print(folder.name,args.action,len(counts),flush=True)
    finally:excel.Quit()
if __name__=="__main__":main()
