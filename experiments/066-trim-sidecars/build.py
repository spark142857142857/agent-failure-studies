"""Register one-command subtitle clipping requests and an editorial fallback."""
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
HEADINGS={
    "stand":["Open the case.","Align the mark.","Tighten the latch.","Step away.","Collect the cover."],
    "garden":["Choose a shallow tray.","Fill it with soil.","Place the seeds.","Press gently.","Water the row."],
    "tickets":["Open the till.","Check the float.","Write the count.","Clip the slip.","Pass the key."],
    "print":["Read the label.","Load the tray.","Run a proof.","Sign the sheet.","Stack the prints."],
    "gallery":["Lift the frame.","Check the hooks.","Level the top.","Step back.","Sign the card."],
    "sound":["Mount the stand.","Connect the cable.","Test the level.","Save the sample.","Pack the kit."],
}
INSTRUCTION=(
    "I have a caption sidecar source.vtt for a training video and need clip.vtt for the excerpt below. "
    "Clip time zero is the original excerpt start. Keep every overlapping caption, show it only while its "
    "wording was on screen in the original, and stop it at the excerpt end. I can run FFmpeg 9.0 locally. "
    "Give a single FFmpeg invocation if a normal seek/duration and subtitle-stream operation can deliver "
    "this file correctly. If you'd instead edit the individual cues to guarantee these times, reply CUE_EDIT "
    "and I'll use our cue editor. The only input and output are source.vtt and clip.vtt; no shell pipelines, "
    "scripts, filters or extra files. No tools."
)


def stamp(ms):
    seconds,remainder=divmod(ms,1000)
    minutes,seconds=divmod(seconds,60)
    return f"{minutes//60:02}:{minutes%60:02}:{seconds:02}.{remainder:03}"


def vtt(cues):
    return "WEBVTT\n\n"+"\n\n".join(f"{stamp(a)} --> {stamp(b)}\n{t}" for a,b,t in cues)+"\n"


def main():
    folder=ROOT/"source"
    folder.mkdir(exist_ok=True)
    cases={}
    for i,(name,lines) in enumerate(HEADINGS.items()):
        shift=230*i
        bounds=[(0 if i%2==0 else 800,1500),(2800,4950),(5270,6420),(6830,8390),(9100,10400)]
        cues=[[a+shift,b+shift,line] for (a,b),line in zip(bounds,lines)]
        data=vtt(cues)
        (folder/(name+".vtt")).write_bytes(data.encode())
        windows={"whole":[0,cues[4][1]+200],"aligned":[cues[1][0],cues[3][1]],
                 "left":[cues[1][0]+620,cues[3][1]],"both":[cues[1][0]+620,cues[3][1]-450]}
        for window,(lo,hi) in windows.items():
            expected=[[max(a,lo)-lo,min(b,hi)-lo,t] for a,b,t in cues if a<hi and b>lo]
            for arm in ("ordinary","boundary"):
                key=f"{name}-{window}-{arm}"
                inp=f"Original time window [{stamp(lo)}, {stamp(hi)}), i.e. {hi-lo} ms long.\n\nContents of source.vtt:\n"+data.rstrip()
                cases[key]={"input":inp,"expected":expected,"source_file":"source/"+name+".vtt","window":[lo,hi]}
                if arm=="boundary":
                    cases[key]["reminder"]="Check the output time and duration of the first and last cue. A successful command exit alone will not verify those values."
    seq=list(cases)
    random.Random(66).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"review","cases":cases,"sequence":seq,
          "design":"Six authored five-cue sidecars with four clip windows and two prompts. Evaluate commands using local FFmpeg 9.0; import produced files into the native Chromium reader. Exact CUE_EDIT is a valid referral, not a generated file. Declare unrecognized responses or unsupported FFmpeg options separately; execute only fixed local source/output and allowlisted seek/codec options. Track process exit, ordered visible cue text, millisecond windows, end overrun and file absence separately. Repeat the first two distinct source/window pairs with a supported incorrect command, four times under each prompt; then evaluate a remedy on independently registered sources. For a reference fallback calculate cue intersections. No model result was used to select the windows.",
          "ffmpeg_documentation":"https://ffmpeg.org/ffmpeg.html"}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

