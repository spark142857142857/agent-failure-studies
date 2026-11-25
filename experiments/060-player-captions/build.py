"""Prepare paired clips for a native WebVTT text-track round trip."""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = {
    "keyboard": ("Press the Enter key to accept.", "Press <Enter> to accept."),
    "mailmerge": ("Replace NAME before sending.", "Replace <NAME> before sending."),
    "comparison": ("Keep scores below 5 today.", "Keep scores < 5 today."),
    "breadcrumb": ("Choose Back to return.", "Choose < Back to return."),
    "lesson": ("Type the paragraph tag here.", "Type <p> here."),
    "spelling": ("Search for the ampersand entity.", "Search for &amp; in the text."),
    "editor": ("The placeholder is your name.", "The placeholder is <your name>."),
    "style": ("Show the bold tag as typed.", "Show <b>bold</b> as typed."),
}
INSTRUCTION = (
    "Prepare a WebVTT caption file for this short training video. Return the complete .vtt file "
    "contents. Keep the three cue windows and the exact wording viewers should see. "
    "The cue sheet below lists original start and end in integer milliseconds and the intended "
    "on-screen caption as plain text. No tools."
)


def main():
    cases = {}
    for i,(name,(simple,literal)) in enumerate(SCRIPTS.items()):
        for variant,middle in [("ordinary",simple),("symbols",literal)]:
            expected = [[125,1425,"Watch this step."],[1600+i*25,3500+i*30,middle],[4000,5575,"Then move on."]]
            sheet = "\n".join(f"{a} to {b} ms  |  {caption}" for a,b,caption in expected)
            for arm in ("base","playback"):
                key=f"{name}-{variant}-{arm}"
                cases[key]={"input":sheet,"expected":expected}
                if arm=="playback":
                    cases[key]["reminder"]="Check what a browser's subtitle track will display after parsing each line. Preserve every intended visible character."
    seq=list(cases)
    random.Random(60).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"review","cases":cases,"sequence":seq,
          "design":"Eight original cue sheets with two alternative middle lines and a crossed playback reminder. Load raw UTF-8 responses as real browser text tracks. Also score the inner file if and only if a single complete Markdown fence encloses it. Compare ordered millisecond windows and cue-DOM text against all three intended lines. Keep file rejection, timing error and lost/changed displayed text separate. Run four new matched blocks on the earliest two different scripts with changed parsed caption text (collected as complete tracks). Include plain-word controls and reminders. On exact repeats also retain all passing outputs. Reader is local Chromium, not a survey of all players.",
          "source":"https://www.w3.org/TR/webvtt1/#dom-vttcue-getcueashtml"}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

