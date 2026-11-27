"""Check baseline formulas inside the source XLSX packages, retaining formats and sheet structure."""
import argparse
import hashlib
import io
import re
import tarfile
import tempfile
import zipfile
from pathlib import Path
from forum_books import TASKS,EXTENSION,SOURCES
from forum_excel import approve,proposed,same,value
from relay import HERE,read,write

def office_input(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        if any(re.search(r"(?:vbaProject|xl/connections|xl/externalLinks/|xl/embeddings/|xl/queryTables/|_xmlsignatures)",n,re.I) for n in names):
            return "Workbook contains a connection, external dependency or embedded object"
        for n in names:
            if n.endswith(".rels") and b'TargetMode="External"' in z.read(n):
                return "External relationship in workbook"
            if n.startswith("xl/") and n.endswith(".xml"):
                content=z.read(n).decode("utf8",errors="replace")
                if re.search(r"(?:WEBSERVICE|RTD|REGISTER\.ID|DDE|EXEC|CALL)\s*\(",content,re.I):
                    return "Workbook contains a function outside the offline interface"
    return None

def load_files(directory,tasks):
    output={}
    ids={i for i,_ in tasks}
    for si,(name,digest,prefix) in enumerate(SOURCES):
        path=directory/name;assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
        with tarfile.open(path) as archive:
            for id in ids:
                for i in ([1] if si==0 else [2,3]):
                    suffix="init" if si==0 else "input"
                    p=f"{prefix}/spreadsheet/{id}/{i}_{id}_{suffix}.xlsx"
                    output[(id,f"book{i}")]=archive.extractfile(p).read()
    return output

def check(excel,path,case,response,rollup=False):
    e=case["expected"]
    try:
        mode,payload=proposed(response)
        for f in payload.values() if mode=="map" else [payload]:approve(f,e["inputs"])
        if mode=="map" and not set(payload)<=set(e["cells"]):raise ValueError("Cell outside destination")
    except (ValueError,KeyError,TypeError) as exc:return {"status":"unassessed","reason":str(exc)}
    book=excel.Workbooks.Open(str(path),UpdateLinks=0,ReadOnly=True,IgnoreReadOnlyRecommended=True,AddToMru=False)
    try:
        sheet=book.Worksheets(e["sheet"]);area=sheet.Range(e["area"]);area.ClearContents();anchor=area.Cells(1,1)
        if mode=="map":
            for pos,f in payload.items():sheet.Range(pos).Formula2=f
        else:
            anchor.Formula2=payload
            if mode=="fill" and area.Count>1:
                rel=anchor.Formula2R1C1;anchor.ClearContents();area.Formula2R1C1=rel
        excel.Calculate()
        vals={a:value(sheet.Range(a)) for a in e["cells"]}
        measured={"status":"measured","cells":vals,"differences":{k:{"observed":v,"reference":e["cells"][k]} for k,v in vals.items() if not same(e["cells"][k],v)}}
        if rollup:
            total=sheet.Range("N20");total.Formula2="=SUM("+e["area"]+")"
            count=sheet.Range("N21");count.Formula2="=COUNT("+e["area"]+")"
            excel.Calculate()
            measured["sum_and_count"]={"sum":value(total),"numeric_cells":value(count),"reference_sum":sum(e["cells"].values())}
        return measured
    except Exception as exc:
        from pywintypes import com_error
        if isinstance(exc,com_error):return {"status":"excel_rejected","reason":str(exc.excepinfo[2] if exc.excepinfo else exc.hresult)}
        raise
    finally:book.Close(False)

if __name__=="__main__":
    import win32com.client
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("--extension",action="store_true");ap.add_argument("--verify",action="store_true");args=ap.parse_args()
    items=EXTENSION if args.extension else TASKS;raws=load_files(args.source,items)
    with tempfile.TemporaryDirectory(prefix="atlas-forum-original-") as temp:
        excel=win32com.client.DispatchEx("Excel.Application")
        try:
            excel.Visible=False;excel.DisplayAlerts=False;excel.AskToUpdateLinks=False;excel.AutomationSecurity=3
            for n,(id,slug) in enumerate(items,1109 if args.extension else 1093):
                folder=HERE.parent/f"{n}-{slug}";variants={**read(folder/"pilot.json")["cases"],**read(folder/"held-out.json")["cases"]}
                path,=(folder/"runs/pilot").glob("*/response.txt");reply=path.read_bytes();results={}
                for k,c in variants.items():
                    raw=raws[(id,k)];assert hashlib.sha256(raw).hexdigest()==c["source"]["input_sha256"]
                    reason=office_input(raw)
                    if reason:results[k]={"status":"unassessed","reason":reason};continue
                    file=Path(temp)/(id+"-"+k+".xlsx");file.write_bytes(raw)
                    results[k]=check(excel,file,c,reply.decode())
                row={"run":path.parent.name,"response_sha256":hashlib.sha256(reply).hexdigest(),"tests":results}
                data={"application":"Microsoft Excel","build":str(excel.Build),"scope":"Original source workbook; formula applied only to requested area.","runs":[row]}
                destination=folder/"evaluations/pilot-files.json"
                if args.verify:assert read(destination)==data
                else:write(destination,data)
                print(n,[v["status"] for v in results.values()],flush=True)
        finally:excel.Quit()
