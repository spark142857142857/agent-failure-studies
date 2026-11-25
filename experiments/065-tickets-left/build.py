"""Ask for remaining ticket inventory on the same maps used for adjacent-seat selection."""
import hashlib
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PRIOR=ROOT.parent/"059-theatre-sections"
INSTRUCTION=(
    "The event desk needs the number of tickets still available for sale. Give the remaining "
    "seat count in the LEFT, CENTER and RIGHT sections, plus the total for the whole room. "
    "Include all rows, even single seats. Return CSV with header left,center,right,total and one "
    "data row. Read only the supplied current inventory. No tools."
)


def main():
    (ROOT/"maps").mkdir(exist_ok=True)
    prior=json.loads((PRIOR/"pilot.json").read_text(encoding="utf8"))
    source=json.loads((PRIOR/"inventory.json").read_text(encoding="utf8"))
    cases={}
    for name,rows in source.items():
        subtotals=[sum(sum(row[b]) for row in rows) for b in range(3)]
        expected=[["left","center","right","total"],list(map(str,[*subtotals,sum(subtotals)]))]
        picture=(PRIOR/"maps"/(name+"-theatre.png")).read_bytes()
        assert hashlib.sha256(picture).hexdigest()==next(iter(prior["cases"][name+"-theatre-image"]["images"].values()))
        image="maps/"+name+".png"
        (ROOT/image).write_bytes(picture)
        for mode in ("image","text"):
            for arm in ("ordinary","byrow"):
                key=f"{name}-{mode}-{arm}"
                case={"input":"Use this booking map." if mode=="image" else prior["cases"][name+"-theatre-text"]["input"],"expected":expected}
                if mode=="image":
                    case["images"]={image:hashlib.sha256(picture).hexdigest()}
                if arm=="byrow":
                    case["reminder"]="Count each section separately in each row, then add the row counts and verify the total before sending the CSV."
                cases[key]=case
    seq=list(cases)
    random.Random(65).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":seq,
          "design":"Count all available tickets in the twelve previously registered 90-seat theatre inventories. The theatre images are byte-identical to study 059; the typed inventories are the same source strings. Cross presentation with a row-count reminder. Separate section errors, grand-total errors, internal arithmetic consistency and formatting. For the earliest two distinct layouts with a numerical miss, collect four fresh matched blocks of all four conditions. After observing a miss, test a remedy on separately registered fresh inventories. One conversation can yield four related values."}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

