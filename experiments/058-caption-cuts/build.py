"""Register cue sheets relative to original footage; compute a reference edited timeline."""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INSTRUCTION = (
    "I removed the listed ranges from the original video and closed the gaps. Retime my "
    "caption sheet for the edited video. All times are integer milliseconds on the original timeline; "
    "ranges include the start and exclude the end. Keep the original cue ID wherever any of its footage survives. "
    "For a cue spanning a cut, its surviving pieces now meet and need one cue. Drop cues whose footage "
    "is entirely removed. Return CSV with header cue,start_ms,end_ms, one row per surviving cue. No tools."
)
SHEETS = {
    "plant": [(0,1200),(1200,2950),(3050,5075),(5100,6450),(6600,8110),(8350,9600)],
    "print": [(125,1175),(1300,3030),(3200,4600),(4600,6500),(6650,8140),(8600,9950)],
    "bake": [(150,975),(1100,2900),(3080,4900),(5150,6680),(6850,8275),(8300,9750)],
    "mend": [(50,1450),(1700,3100),(3380,5070),(5200,6900),(7050,8410),(8700,9990)],
}
NAMES = {"plant":"potting demo","print":"printing demo","bake":"baking demo","mend":"sewing demo"}


def project(point, cuts):
    return point - sum(max(0, min(point, end)-start) for start,end in cuts)


def main():
    cases = {}
    for name, cues in SHEETS.items():
        start,end = cues[1]
        early = (start+170,end-125)
        late = (cues[3][1]-255,cues[4][1])
        for key, cuts in [("one",[early]),("two",[early,late])]:
            sheet = [f"Original {NAMES[name]} cue sheet:", "cue,start_ms,end_ms"]
            expected = [["cue","start_ms","end_ms"]]
            for i,(a,b) in enumerate(cues,1):
                cue = "C"+str(i)
                sheet.append(f"{cue},{a},{b}")
                left,right = project(a,cuts),project(b,cuts)
                if left<right:
                    expected.append([cue,str(left),str(right)])
            sheet += ["","Remove from original footage (start_ms,end_ms):"]+[f"{a},{b}" for a,b in cuts]
            cases[name+"-"+key] = {"input":"\n".join(sheet), "expected":expected}
    seq = list(cases)
    random.Random(58).shuffle(seq)
    plan = {"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":seq,
            "design":"Four original cue sheets. Each has an internal cut or the same cut plus a later cut that clips C4 and consumes C5. Report whole delivery, omitted/retained cues and timing errors separately. Independently validate keys by enumerating surviving millisecond frames. Repeat the earliest wrong timeline with its matched version four times each. An entirely correct pilot stops here."}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()

