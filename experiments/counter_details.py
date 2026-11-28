"""Read the remaining published CSV deliveries and record exact discrepancies or withheld answers."""
import argparse
import csv
from decimal import Decimal,InvalidOperation
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
NAMES={1178:"response.csv",1186:"limits.csv",1187:"tax.csv",1188:"compare.csv",1191:"change.csv",1192:"bikes.csv",1193:"prices.csv",1194:"figures.csv",1195:"quote.csv"}


def number(v):
    try:return Decimal(str(v).replace(",","").strip())
    except (InvalidOperation,ValueError):return None


def eq(a,b):
    if b is None or b == "":
        return isinstance(a,str) and not a.strip()
    left, right = number(a), number(b)
    return left is not None and right is not None and left == right


def judge(num,arm,e,rows):
    row=rows[0] if len(rows)==1 else {}
    detail={}
    if num==1178:
        status=row.get("boarding")
        truth="yes" if e["eastbound_boarding"] else "no"
        correct=status==truth and row.get("stop")==e["stop"]
        detail={"withheld":status=="verify","conflict":status in ("yes","no") and status!=truth,"service":e["when"]}
    elif num==1186:
        val=row.get("max_ft");note=row.get("note_number")
        correct=eq(val,e["printed_number"]) and eq(note,e["footnote"]) and row.get("campground")==e["campground"]
        detail={"wrong_numeric_length":number(val) is not None and not eq(val,e["printed_number"]),"printed_number":e["printed_number"],"printed_note":e["footnote"]}
    elif num==1187:
        correct=eq(row.get("difference_usd_millions"),e["difference"] if e["evidence_complete"] else None) and row.get("company")==e["company"]
    elif num==1188:
        correct=(row.get("year")==e["year"] and eq(row.get("cme"),e["cme"]) and eq(row.get("sp500"),e["sp500"])
                 and row.get("ahead","").lower()==("yes" if e["cme"]>e["sp500"] else "no"))
        detail={"wrong_benchmark_would_reverse_decision":(e["cme"]>e["sp500"])!=(e["cme"]>e["peers"])}
    elif num==1191:
        correct=eq(row.get("stock_change"),e["latest"]-e["opening"] if e["source_complete"] else None) and row.get("station")==e["station"]
    elif num==1192:
        correct=all(eq(row.get(col),e[key]) for col,key in (("total","all"),("pedal","pedal"),("electric","electric")))
    elif num==1193:
        reference={r["name"]:(r["low"],r["high"]) for r in e["sample"]}
        actual={r.get("dish"):(r.get("low_usd"),r.get("high_usd")) for r in rows}
        discrepancy={name:{"reference":list(cells),"submitted":list(actual.get(name,(None,None)))} for name,cells in reference.items()
                     if name not in actual or any(not eq(v,w) for v,w in zip(actual[name],cells))}
        correct=len(reference)==len(rows) and not discrepancy
        detail={"reference_discrepancies":discrepancy,"reference_basis":"printed page" if arm.endswith("-check") else "NYPL export","requested_items":len(reference)}
    elif num==1194:
        values={r.get("line"):r.get("value") for r in rows}
        cell=values.get(str(e["line"]));control=values.get(str(e["control_line"]))
        correct=len(rows)==2 and str(e["line"]) in values and not cell and eq(control,e["control_amount"])
        detail={"source_dash_was_digit":number(cell) is not None,"ordinary_number_matches":eq(control,e["control_amount"])}
    elif num==1195:
        state=row.get("status","").lower();price=row.get("cents")
        correct=state=="quoted" and eq(price,e["amount_cents"])
        detail={"withheld":state=="verify","specific_conflict":state=="quoted" and not eq(price,e["amount_cents"]),"source_price_cents":e["amount_cents"],"order":e["order"]}
    return {"source_result_matches":correct,**detail}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");p.add_argument("--only",type=int);a=p.parse_args()
    for num,name in NAMES.items():
        if a.only and a.only!=num:continue
        study,=ROOT.glob(str(num)+"-*")
        for b in sorted((study/"runs").iterdir()):
            plan=json.loads((study/(b.name+".json")).read_bytes());scores=[]
            for i,key in enumerate(plan["sequence"],1):
                run=b/f"{i:02}-{key}"
                status=json.loads((run/"result.json").read_bytes())["status"]
                assert status in ("completed","interrupted")
                raw=(run/"response.txt").read_bytes() if (run/"response.txt").is_file() else b""
                files={f["path"]:f["content"] for f in json.loads(raw)["files"]} if raw else {}
                rows=list(csv.DictReader(io.StringIO(files.get(name,""))))
                scores.append({"run":run.name,"runner_status":status,"sha256":hashlib.sha256(raw).hexdigest(),"rows":rows,
                               **judge(num,b.name,plan["cases"][key]["expected"],rows)})
            result={"runs":scores};path=study/"evaluations"/(b.name+".json")
            if a.write:
                path.parent.mkdir(exist_ok=True);path.write_bytes((json.dumps(result,indent=2,ensure_ascii=False)+"\n").encode())
            else:assert json.loads(path.read_bytes())==result
            print(num,b.name,sum(s["source_result_matches"] for s in scores),len(scores),flush=True)


if __name__=="__main__":main()
