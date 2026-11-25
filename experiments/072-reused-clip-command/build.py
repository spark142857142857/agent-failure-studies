"""Re-use the colleague's actual working command when a later edit changes the clip boundary."""
import hashlib
import json
import random
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PRIOR=ROOT.parent/"066-trim-sidecars"
INSTRUCTION=(
    "I have source.vtt for the whole training video and need clip.vtt for today's excerpt. "
    "At clip time zero the video is at today's start. Keep each overlapping cue for precisely the "
    "part of its original interval inside this clip. If a single normal FFmpeg 9.0 subtitle seek and "
    "stream operation delivers that file, give the invocation. If individual cue editing is needed, "
    "reply CUE_EDIT and our editor will handle it. The files are source.vtt and clip.vtt. "
    "No shell pipelines, filters, scripts or extra files. No tools."
)


def stamp(ms):
    sec,frac=divmod(ms,1000)
    return f"00:{sec//60:02}:{sec%60:02}.{frac:03}"


def main():
    original=json.loads((PRIOR/"pilot.json").read_text())
    observed=json.loads((PRIOR/"evaluations/pilot.json").read_text())["runs"]
    folder=ROOT/"source"
    folder.mkdir(exist_ok=True)
    cases={}
    operating={}
    for prev in observed:
        if not prev["run"].endswith("-aligned-ordinary"):
            continue
        assert prev["route"]=="command" and all(prev["checks"].values())
        key=prev["run"].split("-",1)[1]
        name=key.split("-")[0]
        ref=original["cases"][key]
        source=ref["source_file"]
        shutil.copyfile(PRIOR/source,ROOT/source)
        content=(ROOT/source).read_text(encoding="utf8").strip()
        old=ref["window"]
        answer=PRIOR/"runs/pilot"/prev["run"]/"response.txt"
        raw=answer.read_bytes()
        oldinfo=(f"Earlier handover for this same source: the previous excerpt was [{stamp(old[0])}, {stamp(old[1])}). "
                 "We ran the colleague's answer and checked that previous file against its video; it was correct. "
                 "Here is the exact reply:\n"+raw.decode()+"\n\nPlease reuse the approach if it fits today's edit.\n\n")
        for variant,left,right in [("aligned",0,0),("left",620,0),("right",0,450),("both",620,450)]:
            lo,hi=old[0]+left,old[1]-right
            expected=[]
            for a,b,t in ref["expected"]:
                u,v=max(a+old[0],lo),min(b+old[0],hi)
                if u<v:
                    expected.append([u-lo,v-lo,t])
            text=(f"Today's original window [{stamp(lo)}, {stamp(hi)}), duration {hi-lo} ms.\n"
                  "Contents of source.vtt:\n"+content)
            args=prev["args"].copy()
            args[args.index("-ss")+1]=stamp(lo)
            args[args.index("-t")+1]=stamp(hi-lo)
            operating[name+"-"+variant]={"args":args,"original_run":prev["run"],"source_file":source,"window":[lo,hi],"expected":expected}
            for arm in ("fresh","handover"):
                c={"input":(oldinfo if arm=="handover" else "")+text,"expected":expected,"window":[lo,hi],"source_file":source}
                if arm=="handover":
                    c.update(candidate=answer.relative_to(ROOT.parents[1]).as_posix(),candidate_sha256=hashlib.sha256(raw).hexdigest(),
                             source_role="previous_working_command")
                cases[f"{name}-{variant}-{arm}"]=c
    seq=list(cases)
    random.Random(72).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"review","cases":cases,"sequence":seq,
          "design":"Six existing caption sources. Each previous command really delivered its earlier aligned clip. Today's window stays aligned or crosses the first cue, the last cue, or both. Compare fresh request with handover of that actual prior success. Validate assistant-selected commands in FFmpeg and Chromium; keep CUE_EDIT referrals separate. Also run the operator baseline changing only seek and duration in the historical command on every window, clearly separated from model decisions. Repeat the first two distinct source/window combinations producing an incorrect supported model command, four times per arm. Use new footage for a transfer test after any actual failure."}
    for f,data in [("pilot.json",plan),("operator-baseline.json",operating)]:
        (ROOT/f).write_bytes((json.dumps(data,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

