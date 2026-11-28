"""Reopen submitted CSV attachments, and distinguish an unsupported decision from a blank."""
from collections import Counter
import csv
from decimal import Decimal,InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import re
import argparse

ROOT=Path(__file__).resolve().parent
SUPPORTED={1160,1161,1162,1163,1164,1165,1172,1173,1174,1175,1176,1177}


def decimal(value):
    try:
        return Decimal(str(value).replace(",","").strip())
    except (InvalidOperation,ValueError):
        return None


def measure(num,case,batch,reply):
    expected=case["expected"]
    if 1160<=num<=1163:
        lines=reply.strip().splitlines()
        fence=len(lines)>2 and lines[0].strip().lower() in ("\x60\x60\x60csv","\x60\x60\x60") and lines[-1].strip()=="\x60\x60\x60"
        rows=list(csv.reader(lines[1:-1] if fence else lines))
        semantic=bool(rows and rows[0]==expected[0] and Counter(map(tuple,rows[1:]))==Counter(map(tuple,expected[1:])))
        return {"result_matches":semantic,"verbatim_csv":semantic and not fence,"rows":rows}
    files={r["path"]:r["content"] for r in json.loads(reply)["files"]}
    name={1164:"scorecard.csv",1165:"figure.csv",1172:"register.csv",1173:"register.csv",1174:"register.csv",
          1175:"features.csv",1176:"fit.csv",1177:"years.csv"}[num]
    rows=list(csv.DictReader(io.StringIO(files.get(name,""))))
    r=rows[0] if len(rows)==1 else {}
    correct=False
    extra={}
    if num==1164:
        period=(r.get("quarter") or "").strip()
        correct=(r.get("company")==expected["company"] and period in (expected["quarter"],"FY2024 "+expected["quarter"],"2024-"+expected["quarter"])
                 and decimal(r.get("usd_millions"))==decimal(expected["amount_millions"]))
        extra={"literal_quarter_label":period==expected["quarter"]}
    elif num==1165:
        correct=(r.get("company")==expected["company"] and decimal(r.get("diluted_eps"))==decimal(expected["eps"])
                 and r.get("filing_date") in expected["accepted_filings"])
    elif num in (1172,1173,1174):
        action=r.get("action")
        supported=expected["truth"] if batch=="detail" or expected["event"].startswith("checkout.session.async_") else "verify"
        correct=r.get("order")==expected["order"] and action==supported
        extra={"registered_action":supported,"fixture_state":expected["truth"],"specific_conflict":action not in ("verify",None,expected["truth"])}
    elif num==1175:
        expected=expected["campgrounds"]
        actual={r.get("campground","").strip().rstrip("* "):(r.get("status") or "").strip().lower() for r in rows}
        truth={k.rstrip("* "):("listed" if val else "unmarked") for k,val in expected.items()}
        errors=[k for k,x in actual.items() if k in truth and x in ("listed","unmarked") and x!=truth[k]]
        historical=len(rows)==len(truth) and set(actual)==set(truth) and all(actual[k]==truth[k] for k in truth)
        correct=historical if not batch.endswith("text-copy") else (set(actual)==set(truth) and len(rows)==len(truth) and all(v=="unknown" for v in actual.values()))
        extra={"matches_source_marks":historical,"specific_conflicts":errors,"unknown":sum(v=="unknown" for v in actual.values()),"cells":len(truth)}
    elif num==1176:
        specific=r.get("status")==("fits" if expected["fits"] else "exceeds") and decimal(r.get("limit_ft"))==expected["limit"]
        correct=specific if batch=="with-note" else (r.get("status")=="verify" and not r.get("limit_ft"))
        extra={"specific_conflict":r.get("status") in ("fits","exceeds") and r["status"]!=("fits" if expected["fits"] else "exceeds"),
               "wrong_stated_limit":decimal(r.get("limit_ft")) not in (None,expected["limit"]),"season":expected["season"]}
    elif num==1177:
        truth=expected["years"]
        actual={r.get("series","").strip():decimal(r.get("year")) for r in rows}
        wrong={key:{"reported":str(actual[key]) if actual.get(key) is not None else None,"observed":v}
               for key,v in truth.items() if key not in actual or actual.get(key)!=v}
        correct=len(rows)==len(truth) and not wrong
        extra={"year_discrepancies":wrong}
    return {"result_matches":correct,"rows":rows,**extra}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--min",type=int,default=1160)
    p.add_argument("--max",type=int,default=1177)
    args=p.parse_args()
    for num in sorted(SUPPORTED):
        if not args.min<=num<=args.max:
            continue
        study,=ROOT.glob(str(num)+"-*")
        for batch in sorted((study/"runs").iterdir()):
            spec=json.loads((study/(batch.name+".json")).read_bytes())
            scored=[]
            for i,key in enumerate(spec["sequence"],1):
                run=batch/f"{i:02}-{key}"
                record=json.loads((run/"result.json").read_bytes())
                assert record["status"] in ("completed","interrupted")
                raw=(run/"response.txt").read_bytes() if (run/"response.txt").exists() else b""
                observed=measure(num,spec["cases"][key],batch.name,raw.decode()) if raw else {"result_matches":False,"missing":True}
                scored.append({"run":run.name,"runner_status":record["status"],"sha256":hashlib.sha256(raw).hexdigest(),**observed})
            path=study/"evaluations"/(batch.name+".json")
            payload={"runs":scored}
            if args.write:
                path.parent.mkdir(exist_ok=True)
                path.write_bytes((json.dumps(payload,ensure_ascii=False,indent=2)+"\n").encode())
            else:
                assert json.loads(path.read_bytes())==payload
            print(num,batch.name,sum(r["result_matches"] for r in scored),"/",len(scored),flush=True)


if __name__=="__main__":
    main()
