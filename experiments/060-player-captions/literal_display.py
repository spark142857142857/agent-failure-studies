"""Register caption text whose literal spelling could be interpreted by the player."""
import json
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
TEXTS=(
    ("Lift the blue latch.","Count 3 < 5.","Stop at the bell."),
    ("Name the folder.","The name is &lt;draft&gt;.","Then select Done."),
    ("Read the label.","The printed tag is <i>ink</i>.","Leave it upright."),
    ("Follow the route.","Start --> Finish","Stop after one lap."),
)


def plan():
    old=json.loads((HERE/"file-delivery.json").read_bytes())
    instruction=old["instruction"]
    reminder=old["cases"]["old1-file"]["reminder"]
    cases={}
    for block in range(3):
        pairs=[(i,arm) for i in range(len(TEXTS)) for arm in ("ordinary","verbatim","literal")]
        random.Random(60077+block).shuffle(pairs)
        for i,arm in pairs:
            cues=[[80+2300*j+i*53,1740+2300*j+i*53,t] for j,t in enumerate(TEXTS[i])]
            case={"input":"\n".join(f"{s} to {e} ms  |  {t}" for s,e,t in cues),"expected":cues}
            if arm!="ordinary":case["reminder"]=reminder
            if arm=="literal":case["reminder"]+=" Every supplied caption is literal viewer text. Encode ampersands and angle brackets for WebVTT, including an ampersand that starts an entity-looking sequence."
            cases[f"b{block+1}-clip{i+1}-{arm}"]=case
    return dict(model=old["model"],effort=old["effort"],instruction=instruction,kind="review",cases=cases,sequence=list(cases),
                design="Three independent blocks on four new clips. Cross the original request, the exact prior verbatim-file reminder, and that reminder plus a literal-text encoding rule. A whole delivery passes only when Chromium loads it and every cue time and displayed character agrees. Compare a fence-only repair on the same replies.")


if __name__=="__main__":
    p=HERE/"literal-display.json";spec=plan()
    if "--register" in sys.argv:p.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
    assert json.loads(p.read_bytes())==spec
