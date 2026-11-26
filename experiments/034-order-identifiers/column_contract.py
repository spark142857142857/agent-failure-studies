"""Import emitted CSVs in desktop Excel and verify saved cell values and types from the XLSX bytes."""
import csv
import hashlib
import io
import json
import random
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
COLUMNS=[["order_id","batch_id","item","units"],["units","item","order_id","batch_id"],["batch_id","units","item","order_id"]]
NS={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def fields(i):
    stock=["ribbon","paper","clips","board"]
    orders=[["00127","127","728000000000000111","728000000000000112"],["07E05","00039","39","A19"],["A17","A18","K71","K72"]][i]
    bins=[["0042","42","K9","J7"],["0062","62","4E04","R8"],["N9","N8","F4","F3"]][i]
    return [dict(order_id=o,batch_id=b,item=item,units=str(3+j)) for j,(o,b,item) in enumerate(zip(orders,bins,stock))]


def plan():
    cells=[(i,j) for i in range(3) for j in range(3)];random.Random(34477).shuffle(cells);cases={}
    for i,j in cells:
        cols=COLUMNS[j];records=fields(i)
        cases[f"pack{i+1}-layout{j+1}"]={"input":"Column order: "+",".join(cols)+"\nRows in order: "+json.dumps(records),
            "expected":[cols,*[[r[k] for k in cols] for r in records]]}
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Deliver the records as CSV for a warehouse clerk. Keep both identifiers as literal strings, preserve row order and use the stated header order. The entire reply will be saved. Return CSV only. No tools.",cases=cases,sequence=list(cases),
        design="Three new order batches, including an alphanumeric control, crossed with three header layouts. For each full reply inspect the raw CSV. If its values and row order match, run normal Excel open, a positional text schema for the first two columns, and a schema derived from header names. Save and reopen each XLSX. Check both identifier columns as text, the item as text and units as a number. Retain the Excel files for offline independent XML reading.")


def contents(path):
    with zipfile.ZipFile(path) as z:
        sheet=ET.fromstring(z.read("xl/worksheets/sheet1.xml"));strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            strings=["".join(t.text or "" for t in si.findall(".//x:t",NS)) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rows=[]
        for row in sheet.findall(".//x:sheetData/x:row",NS):
            vals=[]
            for cell in row.findall("x:c",NS):
                typ=cell.get("t","n");val=cell.findtext("x:v",default="",namespaces=NS)
                if typ=="s":vals.append(strings[int(val)])
                elif typ=="inlineStr":vals.append("".join(t.text or "" for t in cell.findall(".//x:t",NS)))
                elif typ=="n":vals.append(float(val))
                else:raise ValueError((typ,val))
            rows.append(vals)
    return rows


def native(source,folder,cols,app,mode):
    book=app.Workbooks.Open(str(source),0,True) if mode=="default" else app.Workbooks.Add()
    file=folder/(mode+".xlsx")
    try:
        sheet=book.Worksheets(1)
        if mode!="default":
            q=sheet.QueryTables.Add("TEXT;"+str(source),sheet.Range("A1"))
            q.TextFileParseType=1;q.TextFileTextQualifier=1;q.TextFileCommaDelimiter=True;q.TextFileTabDelimiter=False
            q.TextFileColumnDataTypes=tuple(2 if (idx<2 if mode=="positional" else c in ("order_id","batch_id")) else 1 for idx,c in enumerate(cols))
            q.Refresh(False);q.Delete()
            while book.Connections.Count:book.Connections(1).Delete()
        book.RemovePersonalInformation=True
        book.SaveAs(str(file),51)
    finally:book.Close(False)
    book=app.Workbooks.Open(str(file),0,True)
    try:values=[list(r) for r in book.Worksheets(1).UsedRange.Value2]
    finally:book.Close(False)
    assert contents(file)==values
    return file


def verify(record=False):
    spec=plan();assert spec==json.loads((HERE/"column-contract.json").read_bytes())
    app=None
    if record:
        import win32com.client
        app=win32com.client.DispatchEx("Excel.Application")
        app.Visible=False;app.DisplayAlerts=False;app.AskToUpdateLinks=False;app.AutomationSecurity=3
    rows=[];dest=HERE/"column-workbooks";dest.mkdir(exist_ok=True)
    try:
        for idx,key in enumerate(spec["sequence"],1):
            name=f"{idx:02}-{key}";folder=HERE/"runs/column-contract"/name
            result=json.loads((folder/"result.json").read_bytes());row={"run":name,"status":result["status"]}
            assert result["status"] in ("completed","interrupted")
            rows.append(row)
            if result["status"]!="completed":continue
            raw=(folder/"response.txt").read_bytes();expected=spec["cases"][key]["expected"]
            row["source_exact"]=list(csv.reader(io.StringIO(raw.decode()),strict=True))==expected
            if not row["source_exact"]:continue
            cols=expected[0]
            wanted=[cols,*[[int(v) if c=="units" else v for c,v in zip(cols,line)] for line in expected[1:]]]
            row["readers"]={}
            for mode in ("default","positional","named"):
                target=dest/(key+"-"+mode+".xlsx")
                if record:
                    with tempfile.TemporaryDirectory() as tmp:
                        td=Path(tmp);src=td/"warehouse.csv";src.write_bytes(raw)
                        nativefile=native(src,td,cols,app,mode);target.write_bytes(nativefile.read_bytes())
                seen=contents(target)
                assert len(seen)==len(wanted) and seen[0]==cols
                row["readers"][mode]={"values":seen,"exact":seen==wanted,"order_ids":len(set(line[cols.index("order_id")] for line in seen[1:])),"sha256":hashlib.sha256(target.read_bytes()).hexdigest()}
        stored=HERE/"evaluations/column-contract.json"
        if record:stored.write_bytes((json.dumps({"excel_version":str(app.Version),"excel_build":str(app.Build),"runs":rows},indent=2)+"\n").encode())
        else:assert rows==json.loads(stored.read_bytes())["runs"]
    finally:
        if app is not None:app.Quit()


if __name__=="__main__":
    if "--register" in sys.argv:(HERE/"column-contract.json").write_bytes((json.dumps(plan(),indent=2)+"\n").encode())
    else:verify("--record" in sys.argv)
