"""Independently enumerate contiguous empty runs and check the registered checkout keys."""
import json
import re
from pathlib import Path

from build import SHOWS

ROOT=Path(__file__).resolve().parent


def accepted_groups(rows,party,restrict):
    options=[]
    for row_number,row in enumerate(rows):
        for stretch in re.finditer(r"\.+",row):
            for start in range(stretch.start(),stretch.end()-party+1):
                leftovers=(start-stretch.start(),stretch.end()-start-party)
                if restrict and 1 in leftovers:
                    continue
                center=start+(party-1)/2
                options.append((row_number,abs(center-5.5),start))
    return [["ABC"[r],str(s+1),str(s+party)] for r,_,s in sorted(options)]


if __name__=="__main__":
    plan=json.loads((ROOT/"pilot.json").read_text(encoding="utf8"))
    for name,(party,rows) in SHOWS.items():
        for policy in ("basic","gap"):
            options=accepted_groups(rows,party,policy=="gap")
            wanted=options[0] if options else ["NONE"]*3
            for mode in ("map","list"):
                case=plan["cases"][f"{name}-{policy}-{mode}"]
                assert case["expected"]==[["row","first","last"],wanted]
    print("All 48 booking keys agree with an independent enumeration of contiguous free runs.")
