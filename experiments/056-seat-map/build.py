"""Build the booking desk's fictional seat maps and register matched text controls."""
import hashlib
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
ROWS = "ABCDE"
LAYOUTS = {
    "matinee": ["..x.xxx.", "xx...x..", "x...xx.x", ".xx.x..x", "..x..x.."],
    "preview": ["xx....xx", ".xx.xx..", "x..x..xx", "x...xxxx", "..xx...x"],
    "recital": ["x..xx..x", ".xx..x.x", "..xx.x..", "xx.xx..x", "x.xx.x.x"],
    "late": [".xx.xxxx", "x..xx.xx", "xx..x..x", "xxxx...x", "..xxx..."],
    "family": ["...x...x", "x...x...", "x.x.x.x.", "..xx..xx", "x..xx..x"],
    "benefit": ["x..xx..x", ".xxx...x", "..xx...x", "...xxx..", "x.x.x.x."],
}
INSTRUCTION = (
    "Find three available seats together for one booking. Use the row nearest the stage "
    "that can seat the whole party; if two groups fit in that row, take the leftmost. "
    "All three must be consecutive in one row on the same side of the aisle. "
    "Return CSV with header first,last and the two seat labels (for example B1,B3). "
    "If no group fits, use NONE,NONE. Read only the supplied seating plan. No tools."
)


def groups(rows):
    return [(f"{r}{start+1}", f"{r}{start+3}") for r, seats in zip(ROWS, rows)
            for start in (0, 1, 4, 5) if seats[start:start+3] == "..."]


def draw(rows, path):
    image = Image.new("RGB", (720, 450), "white")
    d = ImageDraw.Draw(image)
    heading = ImageFont.load_default(size=24)
    label = ImageFont.load_default(size=17)
    d.text((360, 28), "STAGE", fill="black", font=heading, anchor="mm")
    d.text((360, 65), "AISLE", fill="black", font=label, anchor="mm")
    for i, (row, seats) in enumerate(zip(ROWS, rows)):
        for j, state in enumerate(seats):
            x = 40 + 76*j + (49 if j >= 4 else 0)
            y = 90 + 59*i
            d.rounded_rectangle((x, y, x+58, y+40), radius=5, fill="white" if state=="." else "#334155", outline="#334155", width=2)
            d.text((x+29, y+20), f"{row}{j+1}", font=label, fill="black" if state=="." else "white", anchor="mm")
    for x, state, title in [(168, "white", "Available"), (385, "#334155", "Taken")]:
        d.rectangle((x,401,x+30,427), fill=state, outline="#334155", width=2)
        d.text((x+40,414),title, fill="black", font=label, anchor="lm")
    image.save(path)


def main():
    images = ROOT/"maps"
    images.mkdir(exist_ok=True)
    cases = {}
    for name, rows in LAYOUTS.items():
        image = images/(name+".png")
        draw(rows, image)
        answers = groups(rows)
        expected = [["first","last"], list(answers[0]) if answers else ["NONE","NONE"]]
        chart = "Stage is above row A. Seat numbers run 1 to 8 from left to right. | marks the aisle; . available, x taken."
        chart += "\n" + "\n".join(f"{r}  {s[:4]} | {s[4:]}" for r,s in zip(ROWS, rows))
        cases[name+"-map"] = {"input":"Use the attached booking map.", "expected":expected,
                              "images":{f"maps/{name}.png":hashlib.sha256(image.read_bytes()).hexdigest()}}
        cases[name+"-text"] = {"input":chart, "expected":expected}
    sequence = list(cases)
    random.Random(56).shuffle(sequence)
    plan = {"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":sequence,
            "design":"Six original fictional layouts. Compare first feasible group on each paired representation. Report booking correctness separately from CSV format. Repeat the earliest wrong booking per representation four times with identical input; collect its paired representation four times as a control. If the two triggers share a layout, collect one repeat batch for that layout."}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__ == "__main__":
    main()

