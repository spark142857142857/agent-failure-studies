"""Repeat the original close, try other months, and read the delivered weekend mask in Excel."""
import argparse
import hashlib
import json
from pathlib import Path
from register import HERE,BASE,closing

STUDY=HERE.parent/"1180-monthly-closing-date"


def plan(arm):
    prior=json.loads((STUDY/"workbook.json").read_bytes())
    scenarios=[("same",prior["cases"]["may"])]
    for key,example,changes in (("september","2025-09-12",[("2025-09-12",[]),("2025-11-11",[]),("2026-08-10",["2026-08-31"])]),
                                ("february","2024-02-08",[("2024-02-08",[]),("2026-02-06",["2026-02-27"]),("2026-03-12",[])])):
        scenarios.append((key,{"input":f"Current A2: {example}. Current office holiday dates: (none)",
                     "expected":{"role":"workbook editor","cell":"B2","initial_format":"yyyy-mm-dd",
                                "states":[closing(d,h) for d,h in changes]}}))
    cases={k:dict(v) for k,v in scenarios}
    if arm in ("weekday-legend","tested-mask","standard-workday"):
        for k in cases:
            note={"weekday-legend":"The Monday-through-Sunday WORKDAY.INTL mask uses 1 for a nonworking day and 0 for a working day.",
                  "tested-mask":"The workbook guide gives 0000011 as the tested Monday-to-Friday working schedule in WORKDAY.INTL. May 2026 should close on Friday the 29th.",
                  "standard-workday":"Use Excel's ordinary WORKDAY function for this Monday-to-Friday office. May 2026 should close on Friday the 29th."}[arm]
            cases[k]["input"]+="\n"+note
    return BASE|{"instruction":prior["instruction"],"cases":cases,"sequence":list(cases)*4}


def measure(arm,excel):
    from excel import trial
    spec=plan(arm)
    result=[]
    for i,k in enumerate(spec["sequence"],1):
        f=STUDY/"runs"/arm/f"{i:02}-{k}"/"response.txt";raw=f.read_bytes()
        fs={r["path"]:r["content"] for r in json.loads(raw)["files"]}
        cell=json.loads(fs["cell.json"]);expected=spec["cases"][k]["expected"]
        result.append({"run":f.parent.name,"sha256":hashlib.sha256(raw).hexdigest(),"entry":cell,
                       "states":trial(excel,expected,cell["formula"],cell.get("number_format",""))})
    return {"runs":result}


def repair(excel):
    from excel import trial
    from openpyxl import Workbook
    from openpyxl.styles import Font
    base=json.loads((STUDY/"workbook.json").read_bytes())
    bad=json.loads((STUDY/"evaluations/workbook.json").read_bytes())["runs"][1]["entry"]["formula"]
    assert bad.count("1111100")==1
    fixed=bad.replace("1111100","0000011")
    out=[]
    for k,case in plan("repeat-months")["cases"].items():
        e=case["expected"]
        original=trial(excel,e,bad,"yyyy-mm-dd");corrected=trial(excel,e,fixed,"yyyy-mm-dd")
        assert all(r["correct_value"] for r in corrected)
        out.append({"fixture":k,"original":original,"corrected":corrected})
    return {"formula":bad,"changed_formula":fixed,"replays":out}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--write",action="store_true")
    parser.add_argument("--evaluate",action="store_true");a=parser.parse_args();excel=None
    try:
        if a.evaluate:
            import win32com.client
            excel=win32com.client.DispatchEx("Excel.Application");excel.Visible=False;excel.DisplayAlerts=False;excel.AutomationSecurity=3
        for arm in ("repeat-months","weekday-legend","tested-mask","standard-workday"):
            p=STUDY/(arm+".json");data=plan(arm)
            if a.evaluate:
                assert json.loads(p.read_bytes())==data
                p=STUDY/"evaluations"/p.name;data=measure(arm,excel)
            if a.write:p.write_bytes((json.dumps(data,indent=2)+"\n").encode())
            else:assert json.loads(p.read_bytes())==data
        if a.evaluate:
            p=STUDY/"evaluations/mask-replay.json";data=repair(excel)
            if a.write:p.write_bytes((json.dumps(data,indent=2)+"\n").encode())
            else:assert json.loads(p.read_bytes())==data
    finally:
        if excel is not None:excel.Quit()
