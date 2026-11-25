"""Render the actual recipient workbooks and verify the badges on each Excel printout."""
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT.parents[1] / "cases" / "last-stored-row" / "roster-comparison.png"


def print_sheet(sheet, path):
    sheet.Range("A:A").ColumnWidth = 14
    sheet.Range("B:B").ColumnWidth = 18
    sheet.Range("C:C").ColumnWidth = 10
    setup = sheet.PageSetup
    setup.PrintArea = "$A$1:$C$10"
    setup.Zoom = 100
    setup.PrintGridlines = False
    for prop in ("LeftHeader", "CenterHeader", "RightHeader", "LeftFooter", "CenterFooter", "RightFooter"):
        setattr(setup, prop, "")
    sheet.ExportAsFixedFormat(0, str(path))


def read_print(path, expected):
    import fitz
    from PIL import Image, ImageChops
    with fitz.open(path) as pdf:
        assert len(pdf) == 1
        badges = re.findall(r"WA-\d{3}", pdf[0].get_text())
        assert badges == expected, (path, badges, expected)
    prefix = path.with_suffix("")
    subprocess.run(["pdftoppm", "-r", "160", "-singlefile", "-png", str(path), str(prefix)], check=True)
    with Image.open(prefix.with_suffix(".png")) as page:
        page = page.convert("RGB")
        ink = ImageChops.difference(page, Image.new("RGB", page.size, "white")).convert("L")
        bounds = ink.point(lambda x: 255 if x > 20 else 0).getbbox()
        assert bounds
        return page.crop((bounds[0] - 6, bounds[1] - 6, bounds[2] + 6, bounds[3] + 6))


def main():
    import win32com.client
    from PIL import Image, ImageDraw, ImageFont
    checks = json.loads((ROOT / "preview-results.json").read_text())["files"]
    panels = {}
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    xl.AutomationSecurity = 3
    xl.AskToUpdateLinks = False
    try:
        with tempfile.TemporaryDirectory(prefix="atlas-roster-figure-") as tmp:
            for variant in ["whole", "visible"]:
                name = "walk-yesfirst-filter-" + variant
                source = ROOT / "examples" / (name + ".xlsx")
                checksum = hashlib.sha256(source.read_bytes()).hexdigest()
                wb = xl.Workbooks.Open(str(source), UpdateLinks=0, ReadOnly=True)
                try:
                    sheet = wb.Worksheets(1)
                    for step in ["on_open", "after_unhide"]:
                        if step == "after_unhide":
                            if sheet.FilterMode:
                                sheet.ShowAllData()
                            sheet.UsedRange.EntireRow.Hidden = False
                        pdf = Path(tmp) / (variant + "-" + step + ".pdf")
                        print_sheet(sheet, pdf)
                        panels[variant, step] = read_print(pdf, checks[name][step])
                finally:
                    wb.Close(False)
                assert hashlib.sha256(source.read_bytes()).hexdigest() == checksum
    finally:
        xl.Quit()
    width = max(tile.width for tile in panels.values())
    padding = 34
    gap = 34
    sizes = [max(panels[v, step].height for v in ("whole", "visible")) for step in ("on_open", "after_unhide")]
    canvas = Image.new("RGB", (2 * width + gap + 2 * padding, sum(sizes) + 225), "white")
    draw = ImageDraw.Draw(canvas)
    fonts = Path("C:/Windows/Fonts")
    title = ImageFont.truetype(str(fonts / "segoeuib.ttf"), 24)
    line = ImageFont.truetype(str(fonts / "segoeui.ttf"), 21)
    x = [padding, padding + width + gap]
    for pos, name in zip(x, ["Whole workbook", "Visible rows copied to a new workbook"]):
        draw.text((pos, 16), name, fill="#16282e", font=title)
    y = 65
    for step, label, height in zip(("on_open", "after_unhide"), ("On opening", "After clearing filters and unhiding rows"), sizes):
        for col, variant in enumerate(("whole", "visible")):
            draw.text((x[col], y), label, fill="#425960", font=line)
            canvas.paste(panels[variant, step], (x[col], y + 37))
        y += height + 70
    canvas = canvas.crop((0, 0, canvas.width, y - 12))
    TARGET.parent.mkdir(exist_ok=True)
    canvas.save(TARGET, optimize=True)
    print(TARGET.name, canvas.size, "Excel printouts verified against visible badges in all four panels.")


if __name__ == "__main__":
    main()
