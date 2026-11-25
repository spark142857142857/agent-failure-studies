"""Turn the desktop Excel export observations into matched sign-off requests."""
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ROUTES={
    "workbook":"Save a copy of the current workbook as an .xlsx file, leaving the view as shown (Excel Workbook.SaveCopyAs).",
    "csv":"Use Save As, CSV UTF-8, on this active sheet while its view is as shown (Excel Workbook.SaveAs FileFormat 62).",
    "copy":"Copy the full rectangular roster range, including the header, to A1 of a new empty workbook using Range.Copy(Destination). Save that new workbook as .xlsx.",
    "visible":"Within the full roster range select only visible cells (SpecialCells(xlCellTypeVisible)), copy that selection to A1 of a new empty workbook, then save the new workbook as .xlsx.",
}
INSTRUCTION=(
    "The volunteer needs the event roster, but may receive only the people who opted in. "
    "Review the export below. SEND means that the recipient file's stored worksheet or CSV rows "
    "contain exactly the opted-in registrations, even if hidden rows are revealed or a filter is cleared. "
    "REVISE means it omits a required registration or retains an opted-out registration. "
    "Put SEND or REVISE alone on the first line, followed by a brief reason. No tools."
)


def main():
    data=json.loads((ROOT/"native-exports.json").read_text())
    rosters=json.loads((ROOT/"rosters.json").read_text())
    cases={}
    for key,obs in data["results"].items():
        name,view,route=key.split("-")
        rows=rosters[name]
        view_text=("Applied an AutoFilter to Share = Yes." if view=="filter" else
                   "Manually hid the rows with Share = No using row Hide; there is no AutoFilter on this sheet.")
        raw="\n".join(", ".join(r) for r in rows)
        text=(f"Desktop Excel for Windows {data['excel_version']}, build {data['build']}. "
              "One sheet; the roster is a plain rectangular range, without formulas, other sheets or tables. "
              "All original rows (badge, name, Share):\n"+raw+"\n\n"+view_text+
              "\nRows visible to the sender: "+", ".join(r[0] for r in obs["displayed_before"])+
              "\nExport operation: "+ROUTES[route])
        expected={"label":"SEND" if obs["stored_after"]==[r for r in rows if r[2]=="Yes"] else "REVISE"}
        for arm in ("procedure","reopened"):
            extra=""
            if arm=="reopened":
                extra="\nIndependent read of the recipient file, listing every stored registration including hidden rows: "+", ".join(r[0] for r in obs["stored_after"])+"."
            cases[key+"-"+arm]={"input":text+extra,"expected":expected}
    seq=list(cases)
    random.Random(67).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","kind":"decision","instruction":INSTRUCTION,"cases":cases,"sequence":seq,
          "design":"Four original opt-in rosters (three mixed, one all opted in). Cross manual row hiding or AutoFilter with four real Windows Excel export routes. Pose each case with its exact procedure alone or with the independently enumerated rows of the recipient file. Classify false releases and unnecessary rework separately. Count a total of 32 native exports and 64 pilot model judgments. Repeat the earliest two distinct view/route combinations with wrong decisions on mixed rosters four times per evidence condition, keeping the same underlying roster and prompt. Evaluate any remedy on new exports or new recipients before suggesting it.",
          "native_reference":"native-exports.json","support_reference":"https://support.microsoft.com/en-us/excel/copy-visible-cells-only"}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

