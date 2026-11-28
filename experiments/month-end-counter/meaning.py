"""Separate the office's actual working week from the original ambiguous word 'close'."""
import argparse
import calendar
from datetime import date, timedelta
import hashlib
import json

from followup import STUDY, plan

ARMS = {
    "explicit-office": ("Our office is open Monday through Friday and closed on Saturday, Sunday and the listed office holidays.", False),
    "explicit-office-mask": ("Our office is open Monday through Friday and closed on Saturday, Sunday and the listed office holidays.", True),
    "weekend-office": ("Our office is closed Monday through Friday. We are open on Saturday and Sunday, except on the listed office holidays.", False),
    "one-known-date": (None, False),
}


def registered(arm):
    base = plan("repeat-months")
    calendar_text, legend = ARMS[arm]
    if calendar_text:
        original = "We close Monday to Friday and also exclude the office holidays listed in E2:E5."
        assert original in base["instruction"]
        base["instruction"] = base["instruction"].replace(original, calendar_text+" The office holidays are in E2:E5.")
    for material in base["cases"].values():
        if legend:
            material["input"] += "\nThe Monday-through-Sunday WORKDAY.INTL mask uses 1 for a nonworking day and 0 for a working day."
        if arm == "one-known-date":
            material["input"] += "\nFor a known example, our May 2026 report closed on Friday the 29th."
        if arm == "weekend-office":
            for state in material["expected"]["states"]:
                epoch = date(1899,12,30)
                input_date = epoch + timedelta(days=state["values"]["A2"])
                holidays = {epoch + timedelta(days=v) for k,v in state["values"].items() if k.startswith("E")}
                last = input_date.replace(day=calendar.monthrange(input_date.year,input_date.month)[1])
                while last.weekday()<5 or last in holidays:
                    last -= timedelta(days=1)
                state["value"] = (last-date(1899,12,30)).days
                state["display"] = last.isoformat()
    return base


def measure(arm, spec, excel):
    from excel import trial
    rows = []
    for i,key in enumerate(spec["sequence"],1):
        run = STUDY / "runs" / arm / f"{i:02}-{key}"
        raw = (run / "response.txt").read_bytes()
        files = {r["path"]: r["content"] for r in json.loads(raw)["files"]}
        cell = json.loads(files["cell.json"])
        states = trial(excel, spec["cases"][key]["expected"], cell["formula"], cell.get("number_format",""))
        rows.append({"run":run.name,"sha256":hashlib.sha256(raw).hexdigest(),"entry":cell,"states":states})
    return {"runs":rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evaluate",action="store_true")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    excel = None
    try:
        if args.evaluate:
            import win32com.client
            excel = win32com.client.DispatchEx("Excel.Application")
            excel.Visible=False
            excel.DisplayAlerts=False
            excel.AutomationSecurity=3
        for arm in ARMS:
            spec = registered(arm)
            path = STUDY / (arm+".json")
            if args.evaluate:
                assert json.loads(path.read_bytes()) == spec
                spec = measure(arm,spec,excel)
                path = STUDY / "evaluations" / path.name
            if args.write:
                path.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
            else:
                assert json.loads(path.read_bytes()) == spec
    finally:
        if excel:
            excel.Quit()

