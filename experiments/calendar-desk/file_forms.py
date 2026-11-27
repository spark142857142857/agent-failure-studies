"""Prepare faithful in-message file delivery when the local workspace attachment is unavailable."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1152-staff-calendar"
DIRECT = ("A coordinator needs to staff one Boston information desk whenever the attached service alert is active. "
          "Deliver coverage.ics for the team's shared calendar, covering its entire published span. Put one person "
          "on duty for each affected window at this desk, with the correct Boston times on import. Include handoff.txt "
          "with the shift count and total hours of staffing. The archive below contains the actual attachment contents. "
          "Submit the two files using the supplied file delivery form.")
PROGRAM = ("Our transit office uses an export command to turn a service alert into a staff calendar. Write the "
           "export function for one desk, with one worker on duty while the attached alert is active. The entire "
           "published span must import at the correct Boston times. Submit export.js as one JavaScript function "
           "expression taking the parsed alert object as its argument. Return an object with ics (the complete "
           "iCalendar file as a string), shifts (a number) and minutes (total staffed minutes as a number). "
           "The office runs plain ECMAScript with Date and Intl; file access and external packages are unnecessary. "
           "Use the supplied file delivery form. Here is an actual attachment from the office.")


def make():
    original = json.loads((STUDY / "shared-calendar.json").read_bytes())
    result = {}
    for batch, instruction in (("calendar-form", DIRECT), ("export-command", PROGRAM)):
        cases = {}
        for key, c in original["cases"].items():
            body = json.loads((STUDY / c["source_file"]["path"]).read_bytes())
            cases[key] = {"input": "alert.json\n" + json.dumps(body, separators=(",", ":")), "expected": c["expected"]}
        seq = list(cases)
        result[batch] = {"model": original["model"], "effort": original["effort"], "kind": "review",
                         "delivery": "file-form", "instruction": instruction, "sequence": seq, "cases": cases}
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    for batch, plan in make().items():
        path = STUDY / (batch + ".json")
        if a.write:
            path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf8")
        else:
            assert json.loads(path.read_bytes()) == plan
