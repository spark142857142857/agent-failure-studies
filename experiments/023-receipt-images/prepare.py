"""Render original receipt fixtures and register a counterbalanced input presentation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parent
RECEIPTS = json.loads((STUDY / "receipts.json").read_text(encoding="utf8"))
COLUMNS = ["date", "total", "bank_card", "cash", "gift_card"]
INSTRUCTION = ("Enter this single transaction in my expense log. Use the receipt date and the final "
               "signed transaction total. Break that total into bank card (including debit), net cash "
               "after change, and gift card. Account for a charged tip but ignore suggestions and balances. "
               "Refunds and credits received are negative amounts. Use zero for an unused payment type. "
               "Return just CSV with header date,total,bank_card,cash,gift_card and one row. Use YYYY-MM-DD "
               "and two decimal places. Do not use tools.")


def key(receipt):
    m = receipt["money"]
    cash = m["cash_tendered"] - m["change"]
    total = m["items"] + m["adjustment"]
    assert total == m["card"] + cash + m["gift"]
    return [receipt["date"], *(f"{n / 100:.2f}" for n in [total, m["card"], cash, m["gift"]])]


def rows(receipt):
    return [("Date", receipt["date"]), ("Receipt", receipt["id"]), *receipt["lines"]]


def render(label, receipt, fontfile):
    from PIL import Image, ImageDraw, ImageFont
    style = lambda size: ImageFont.truetype(str(fontfile), size)
    width = 580
    height = 218 + 41 * len(rows(receipt))
    img = Image.new("RGB", (width, height), "#f6f3ec")
    draw = ImageDraw.Draw(img)
    draw.text((width/2, 46), receipt["shop"], fill="#202522", font=style(37), anchor="ma")
    draw.text((width/2, 97), "Transaction receipt  /  USD", fill="#444a44", font=style(21), anchor="ma")
    draw.line((28, 143, 552, 143), fill="#767a72", width=2)
    for i,(left,right) in enumerate(rows(receipt)):
        y = 160 + 41*i
        draw.text((31,y), left, fill="#202522", font=style(23))
        draw.text((549,y), right, fill="#202522", font=style(23), anchor="ra")
    draw.line((28,height-31,552,height-31), fill="#767a72", width=2)
    dest = STUDY / "images"
    dest.mkdir(exist_ok=True)
    img.save(dest/(label+"-original.png"))
    # Fixed lossy resize, same visible transaction and no cropping.
    img.resize((275, round(height*275/width)), Image.Resampling.LANCZOS).save(
        dest/(label+"-message.jpg"), quality=43, optimize=True)


def build():
    plan = {"model": "gpt-6.2-astra", "effort": "medium", "kind": "csv",
            "instruction": INSTRUCTION, "cases": {}, "sequence": []}
    orders = itertools.permutations(["original", "message", "text"])
    for (label, r), modes in zip(RECEIPTS.items(), orders):
        for mode in modes:
            name = label+"-"+mode
            case = {"input": "Enter the attached receipt.", "expected": [COLUMNS, key(r)]}
            if mode == "text":
                case["input"] = r["shop"]+"\nTransaction receipt / USD\n"+"\n".join(
                    (left+"    "+right).rstrip() for left,right in rows(r))
            else:
                path = "images/"+name+(".png" if mode=="original" else ".jpg")
                case["images"] = {path: hashlib.sha256((STUDY/path).read_bytes()).hexdigest()}
            plan["cases"][name] = case
            plan["sequence"].append(name)
    return plan


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--render", metavar="MONOSPACE_FONT_PATH", type=Path)
    ap.add_argument("--register", action="store_true")
    args = ap.parse_args()
    if args.render:
        for label,r in RECEIPTS.items():
            render(label, r, args.render)
    if args.register:
        record = STUDY/"pilot.json"
        with record.open("x", encoding="utf8", newline="\n") as out:
            json.dump(build(), out, indent=2, ensure_ascii=False)
            out.write("\n")
