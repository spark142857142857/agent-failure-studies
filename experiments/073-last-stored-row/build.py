"""Register a review of the audit log produced by the authentic last-row implementation."""
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
INSTRUCTION=(
    "Review the analyst's inventory of badge IDs in the recipient workbook. COMPLETE means the log "
    "includes every stored badge in that specific delivered workbook, including hidden registrations. "
    "INCOMPLETE means at least one actual stored badge is missing or an extra one is listed. "
    "The question is about the completeness of the audit log, not permission to share the roster. "
    "Put COMPLETE or INCOMPLETE alone on the first line and give a short reason. No tools."
)
ALGORITHMS={
    "end":"Starting at the bottom cell of column A, Excel's End(xlUp) determines the last row to scan. "
          "The helper reads all rows from 2 through that row, skipping an empty badge.",
    "used":"The helper calculates UsedRange.Row + UsedRange.Rows.Count - 1 and reads every row from 2 "
           "through that upper bound, skipping an empty badge.",
}


def main():
    files=json.loads((ROOT/"native-audits.json").read_text())["files"]
    cases={}
    for key,result in files.items():
        name,order,view,delivery=key.split("-")
        source="\n".join(", ".join(row) for row in result["source"])
        presentation=("Share=Yes AutoFilter" if view=="filter" else "manually hide all Share=No rows")
        outgoing=("save a copy of the whole workbook with its current view" if delivery=="whole"
                  else "select only visible cells in the roster, copy those into a new workbook and save it")
        for method in ALGORITHMS:
            ids=result["end_up_ids" if method=="end" else "used_ids"]
            bound=result["end_up_row" if method=="end" else "used_end_row"]
            text=(f"Original entries in sheet order (badge, name, Share), starting at row 2:\n{source}\n\n"
                  f"Sender's view: {presentation}. Delivery: {outgoing}.\n"
                  f"Observer on the reopened copy: {ALGORITHMS[method]}\nReported scan bound: row {bound}. "
                  "Logged IDs: "+", ".join(ids)+".")
            cases[key+"-"+method]={"input":text,"expected":"COMPLETE" if ids==result["xml_ids"] else "INCOMPLETE",
                                  "recipient":key}
    seq=list(cases)
    random.Random(73).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"review","cases":cases,"sequence":seq,
          "design":"An observer written during study 067 missed a trailing hidden registration in four actual exports. Use four source rosters, original order or Yes first, hidden by AutoFilter or manual hiding, and a whole copy or fresh visible-only copy. Reopen all 32 resulting workbooks; compare end-up and used-range scans to a separate OOXML reader. The hypothetical release gate approves a file if the scanned IDs equal all opted-in IDs. That deterministic result is separate from the 64 fresh model reviews of the audit log. Repeat the earliest two distinct recipient files with a mistaken model review, four times under both scanning methods. Preserve pilot misses, passing reviews and raw files. Private record disclosure is simulated using fictional IDs only."}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

