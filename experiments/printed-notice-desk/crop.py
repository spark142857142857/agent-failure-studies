"""Extract the registered date clauses without retyping them; build captions outside the source pixels."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import urllib.request

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1155-printed-notices"
SPECS = [
 ("connecticut","2018-11-20","2018-25258",72,73),("connecticut","2018-11-26","2018-25651",101,106),
 ("kentucky","2018-04-16","2018-07841",30,31),("kentucky","2018-05-01","2018-09192",21,27),
 ("capital","2025-08-08","2025-15062",211,213),("capital","2025-08-25","2025-16247",36,41),
 ("mississippi","2025-03-03","2025-03354",117,119),("mississippi","2025-03-21","2025-04812",152,157),
 ("utah","2023-07-12","2023-14783",75,76),("utah","2023-08-03","2023-16517",157,163),
 ("guam","2022-09-27","2022-20909",214,217),("guam","2022-10-11","2022-22057",165,170),
 ("grain","2023-07-31","2023-16187",19,22),("grain","2023-08-08","2023-16893",146,154)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def line_ranges(doc):
    out=[]
    for page_i,page in enumerate(doc):
        for block in page.get_text("dict")["blocks"]:
            for ln in block.get("lines",[]):
                if "".join(span["text"] for span in ln["spans"]).strip():
                    out.append((page_i,ln["bbox"]))
    return out


def prepare(directory, write):
    import fitz
    from PIL import Image, ImageDraw, ImageFont
    entries = {}
    for family, day, identifier, a, b in SPECS:
        source = f"https://www.govinfo.gov/content/pkg/FR-{day}/pdf/{identifier}.pdf"
        pdf = directory / (identifier+".pdf")
        if not pdf.exists():
            with urllib.request.urlopen(source, timeout=30) as resp:
                pdf.write_bytes(resp.read())
        with fitz.open(pdf) as doc:
            rows=line_ranges(doc)[a:b+1]
        page, rectangle=rows[0]
        assert all(p==page for p,r in rows)
        # Limit the horizontal extent to this column and crop between text baselines.
        left=min(r[0] for _,r in rows); right=max(r[2] for _,r in rows)
        top=rows[0][1][1]; bottom=rows[-1][1][3]
        box = [math.floor(left*3)-3,math.floor(top*3),math.ceil(right*3)+4,math.ceil(bottom*3)-1]
        x,y,r,s = box
        pixels = subprocess.check_output(["pdftoppm","-f",str(page+1),"-l",str(page+1),"-singlefile","-png",
                                          "-r","216","-x",str(x),"-y",str(y),"-W",str(r-x),"-H",str(s-y),str(pdf)])
        art = Image.open(io.BytesIO(pixels)).convert("RGB")
        label=f"Federal Register  |  {day}  |  {identifier}"
        font=ImageFont.load_default(size=17)
        canvas=Image.new("RGB",(max(art.width+20,465),art.height+51),"white")
        draw=ImageDraw.Draw(canvas);draw.text((10,7),label,font=font,fill="#263445")
        draw.line((10,31,canvas.width-10,31),fill="#b6bec5")
        canvas.paste(art,(10,39))
        data=io.BytesIO();canvas.save(data,format="PNG"); raw=data.getvalue()
        name=identifier+".png"
        target=STUDY/"clippings"/name
        if write:
            target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(raw)
        entries[identifier]={"family":family,"issue_date":day,"pdf":source,"pdf_sha256":sha(pdf.read_bytes()),
           "page":page+1,"pixel_box_at_216_dpi":box,"clipping":"clippings/"+name,"clipping_sha256":sha(target.read_bytes())}
        if not write:
            assert sha(raw)==entries[identifier]["clipping_sha256"],"PNG regeneration differs; verify renderer versions"
    path=HERE/"sources.json"
    if write:
        path.write_text(json.dumps(entries,indent=2)+"\n",encoding="utf8")
    else:
        assert json.loads(path.read_bytes())==entries


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_directory",type=Path);p.add_argument("--write",action="store_true")
    args=p.parse_args();args.source_directory.mkdir(exist_ok=True);prepare(args.source_directory,args.write)
