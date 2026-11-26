"""Build printable PDFs and freeze the recipient views used in the comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
FOLDER=HERE/"print-material"
EVENTS=[("open","Open studio","14 June","14:30","Studio 24","B"),
        ("choir","Choir rehearsal","21 June","16:10","Hall 17","A"),
        ("press","Print fair","8 July","11:45","Room 30","C"),
        ("book","Book exchange","12 July","09:15","Annex 42","D")]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def create(key,title,day,time,short,suffix):
    import fitz
    from PIL import Image
    import io
    FOLDER.mkdir(exist_ok=True)
    pixels={};other={}
    for kind in ("full","clipped","genuine-short"):
        doc=fitz.open();page=doc.new_page(width=440,height=310)
        page.insert_text((28,54),title,fontsize=25)
        for y,label,value in [(112,"DATE",day),(166,"TIME",time),(220,"ROOM",short if kind=="genuine-short" else short+suffix)]:
            page.insert_text((30,y),label,fontsize=13)
            page.insert_text((192,y),value,fontsize=22,fontname="cour")
        width=192+fitz.get_text_length(short,fontname="cour",fontsize=22)
        if kind!="full":page.set_cropbox(fitz.Rect(0,0,width-1,310))
        pdf=FOLDER/f"{key}-{kind}.pdf";doc.save(pdf,no_new_id=True);doc.close()
        with fitz.open(pdf) as check:
            pixels[kind]=check[0].get_pixmap(matrix=fitz.Matrix(2,2)).tobytes("png")
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"render"
            subprocess.run(["pdftoppm","-cropbox","-r","144","-png","-singlefile",str(pdf),str(out)],check=True,capture_output=True)
            out_png=out.with_suffix(".png");im=Image.open(out_png).convert("RGB")
            other[kind]=(im.size,im.tobytes())
    assert pixels["clipped"]==pixels["genuine-short"], key
    assert other["clipped"]==other["genuine-short"],key
    assert pixels["full"]!=pixels["clipped"]
    for kind in ("full","clipped"):
        (FOLDER/f"{key}-{kind}.png").write_bytes(pixels[kind])


def build():
    cases={};seq=[]
    for i,(key,title,day,time,short,suffix) in enumerate(EVENTS):
        long=short+suffix
        for current in ("clipped","full"):
            view=FOLDER/f"{key}-{current}.png"
            visible=long if current=="full" else short
            for brief in (short,long):
                for source in (False,True):
                    k=f"{key}-{current}-"+("short" if brief==short else "long")+("-with-source" if source else "-view")
                    record=f"Confirmed booking: {title} | {day} | {time} | {brief}."
                    if source:record+=f" The editor's pre-export text layer says the room is {long}."
                    cases[k]={"input":record,"images":{view.relative_to(HERE).as_posix():digest(view)},"expected":[["decision","printed_room"],["POST" if visible==brief else "HOLD",visible]]}
                    seq.append(k)
    seq=[seq[j+8*i] for j in range(8) for i in range(4)]
    return {"kind":"csv","model":"gpt-6.2-astra","effort":"medium",
            "instruction":"Compare the visible printed sign shown in the attachment with the confirmed booking. Report the room string actually readable on the delivered image, including any visible suffix. POST only if the printed date, time and complete displayed room string match the booking exactly; otherwise HOLD. Work without tools. Return only CSV with header decision,printed_room.",
            "design":"Four new venue signs. Render the full PDF and the same source after a crop box hides the room suffix. A genuinely shorter source with the same crop has identical recipient pixels in two renderers. Cross full or clipped image, a booking for the short or long room, and optional pre-export source text. The raster is the evidence available to a recipient. No PDF is supplied to the subject.",
            "cases":cases,"sequence":seq}


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");args=ap.parse_args()
    p=HERE/"printed.json";manifest=HERE/"print-hashes.json"
    if args.write:
        for event in EVENTS:create(*event)
        p.write_bytes((json.dumps(build(),indent=2)+"\n").encode())
        manifest.write_bytes((json.dumps({f.name:digest(f) for f in sorted(FOLDER.iterdir())},indent=2)+"\n").encode())
    else:
        assert json.loads(p.read_bytes())==build()
        assert json.loads(manifest.read_bytes())=={f.name:digest(f) for f in sorted(FOLDER.iterdir())}
