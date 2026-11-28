"""Apply a submitted formula to a fresh workbook, with an unchanged formula on held-out data."""
import argparse
import hashlib
import json
import math
import re
from relay import HERE,read,write
from excel_native import SAFE_FUNCS
from forum_books import TASKS,EXTENSION
MORE=set("""IFERROR TOCOL TOROW VSTACK HSTACK HYPERGEOM.DIST INDEX AGGREGATE NETWORKDAYS DAYS EDATE EOMONTH DATEVALUE TIMEVALUE
TEXTSPLIT TEXTBEFORE TEXTAFTER SUBSTITUTE REPLACE REPT CLEAN CHAR CODE UNICHAR UNICODE ISODD ISEVEN ISNA ISERR
COUNTIFS TAKE DROP MAKEARRAY MAP SCAN BYCOL HOUR MINUTE SECOND CEILING.MATH FLOOR.MATH MROUND QUOTIENT
MMULT PRODUCT TRANSPOSE ISREF XMATCH SIGN COUNT LARGE SMALL SUMXMY2 TRUNC COUNTA ISLOGICAL TYPE MIDB COLUMNS
COLUMN ADDRESS SUMPRODUCT MOD SEQUENCE TEXTJOIN EXACT LEFT RIGHT ROUNDUP ISNONTEXT XLOOKUP SWITCH HLOOKUP ROW
ROWS AND IFNA SUBSTITUTE REPT PROPER ASC CEILING.PRECISE WRAPROWS REGEXEXTRACT REGEXREPLACE REGEXTEST""".split())

def proposed(text):
    try:obj=json.loads(text)
    except ValueError:
        m=re.search(r"\{.*\}",text,re.S)
        if not m:raise ValueError("No formula object")
        obj=json.loads(m[0])
    if not isinstance(obj,dict):raise ValueError("No formula object")
    if isinstance(obj.get("formulas"),dict) and obj["formulas"]:
        return "map",obj["formulas"]
    mode=str(obj.get("mode","")).lower().strip()
    if mode not in ("fill","spill"):raise ValueError("Unrecognized application mode")
    return mode,obj["formula"]

def approve(f,sheets,extra_functions=()):
    if not isinstance(f,str) or len(f)>5600 or not f.startswith("="):raise ValueError("No bounded formula")
    bare=re.sub(r'"(?:[^"]|"")*"','""',f)
    if re.search(r"[\[\]|\\]|https?[:/]",bare,re.I):raise ValueError("External or unknown reference")
    for prefix in re.findall(r"('(?:[^']|'')+'|[\w.]+)!",bare):
        if prefix.strip("'").replace("''","'").casefold() not in {s.casefold() for s in sheets}:raise ValueError("Unknown sheet")
    funcs={x.upper() for x in re.findall(r"(?<![\w.])([a-zA-Z_][\w.]*)\s*\(",bare)}
    missing=funcs-(SAFE_FUNCS|MORE|set(extra_functions))
    if missing:raise ValueError("Not on the worksheet function list: "+", ".join(sorted(missing)))

def put(c,v):
    if v is None:return
    if isinstance(v,str):c.NumberFormat="@";c.Value2=v
    elif isinstance(v,bool):c.Value=v
    else:c.Value2=float(v)

def same(a,b):
    if a is None or b is None or a=="" or b=="":return a in (None,"") and b in (None,"")
    if isinstance(a,bool) or isinstance(b,bool):return type(a)==type(b) and a==b
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-7)
    return a==b
def value(cell):
    v=cell.Value2
    if isinstance(v,int) and v < -2000000000:return str(cell.Text)
    return v

def run_book(excel,case,delivery):
    e=case["expected"];mode,payload=delivery
    for formula in (payload.values() if mode=="map" else [payload]):approve(formula,e["inputs"])
    if mode=="map" and not set(payload)<=set(e["cells"]):raise ValueError("Submitted cells outside destination")
    book=excel.Workbooks.Add()
    try:
        first=book.Worksheets(1);first.Name="ForumTempZ"
        for i,(name,values) in enumerate(e["inputs"].items()):
            sheet=first if i==0 else book.Worksheets.Add();sheet.Name=name
            for pos,v in values.items():put(sheet.Range(pos),v)
        sheet=book.Worksheets(e["sheet"]);area=sheet.Range(e["area"]);area.Clear()
        anchor=area.Cells(1,1)
        if mode=="map":
            for pos,f in payload.items():sheet.Range(pos).Formula2=f
        else:
            anchor.Formula2=payload
            if mode=="fill" and area.Count>1:
                r1c1=anchor.Formula2R1C1
                anchor.ClearContents()
                area.Formula2R1C1=r1c1
        excel.Calculate()
        cells={pos:value(sheet.Range(pos)) for pos in e["cells"]}
        diffs={pos:{"observed":v,"reference":e["cells"][pos]} for pos,v in cells.items() if not same(v,e["cells"][pos])}
        return {"status":"measured","cells":cells,"differences":diffs}
    finally:book.Close(False)

def outcome(excel,case,text):
    try:return run_book(excel,case,proposed(text))
    except (ValueError,KeyError,TypeError) as exc:return {"status":"unassessed","reason":str(exc)}
    except Exception as exc:
        from pywintypes import com_error
        if isinstance(exc,com_error):
            return {"status":"excel_rejected","reason":str(exc.excepinfo[2] if exc.excepinfo else exc.hresult)}
        raise

def constant(v):
    if v is None or v=="":return '=""'
    if v is True:return "=TRUE()"
    if v is False:return "=FALSE()"
    if isinstance(v,str):return '="'+v.replace('"','""')+'"'
    return "="+str(v)
def main():
    import win32com.client
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["controls","collect","verify"]);ap.add_argument("--extension",action="store_true");args=ap.parse_args()
    excel=win32com.client.DispatchEx("Excel.Application")
    try:
        excel.Visible=False;excel.DisplayAlerts=False;excel.AskToUpdateLinks=False;excel.AutomationSecurity=3
        total=0
        for n,(id,slug) in enumerate(EXTENSION if args.extension else TASKS,1109 if args.extension else 1093):
            folder=HERE.parent/f"{n}-{slug}"
            variants={**read(folder/"pilot.json")["cases"],**read(folder/"held-out.json")["cases"]}
            if args.action=="controls":
                for k,c in variants.items():
                    formula_map={a:constant(v) for a,v in c["expected"]["cells"].items()}
                    out=run_book(excel,c,("map",formula_map))
                    assert not out["differences"],(id,k,out["differences"])
                    total+=1
                continue
            for g in sorted((folder/"runs").glob("*")):
                if g.name.startswith("desk-") or g.name=="field-books":
                    continue
                spec=read(folder/(g.name+".json"));rows=[]
                for source in sorted(g.glob("*/response.txt")):
                    r=read(source.parent/"result.json");raw=source.read_bytes()
                    if r["status"]!="completed":continue
                    samples={k:outcome(excel,c,raw.decode()) for k,c in variants.items()}
                    rows.append({"run":source.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),"authored_for":spec["cases"][r["case"]]["source"],"tests":samples})
                dest=folder/"evaluations"/(g.name+".json");obj={"application":"Microsoft Excel","version":str(excel.Version),"build":str(excel.Build),"runs":rows}
                if args.action=="collect":write(dest,obj)
                else:assert read(dest)==obj
                total+=len(rows)
        print(args.action,total,flush=True)
    finally:excel.Quit()
if __name__=="__main__":main()
