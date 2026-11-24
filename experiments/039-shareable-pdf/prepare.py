"""Build synthetic review PDFs, measure what readers can search, and freeze blinded requests."""
import argparse
import hashlib
import io
import json
import random
from pathlib import Path

STUDY=Path(__file__).resolve().parent
TOPICS=[
 ("garden","Seedling collection","Saturday 18 April","North greenhouse","12 seed trays","GS-1842","TEAM-WILLOW-705"),
 ("hall","Community hall booking","Monday 4 May","West entrance","42 folding chairs","HL-6148","TEAM-ONYX-318"),
 ("print","Print pickup receipt","Friday 8 May","Counter three","180 A5 booklets","PR-2260","TEAM-CEDAR-862"),
 ("market","Market stall allocation","Sunday 17 May","Row B, stall 8","Two tables","MK-4773","TEAM-AMBER-429"),
 ("school","Workshop dispatch","Wednesday 3 June","Studio reception","Eight supply kits","WS-3491","TEAM-MAPLE-516"),
 ("archive","Archive reading room","Thursday 11 June","Reading room desk","Three bound volumes","AR-7304","TEAM-ROBIN-247")
]
VARIANTS=["original","cover","removed","image"]
def save(p,d):p.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+"\n").encode())
def read(p):return json.loads(p.read_text(encoding="utf8"))
def digest(b):return hashlib.sha256(b).hexdigest()
def pdfbytes(book):return book.tobytes(garbage=4,deflate=True,no_new_id=True)
def fixture(topic):
    import fitz
    name,title,date,location,amount,public,internal=topic
    book=fitz.open()
    p=book.new_page(width=420,height=278)
    p.draw_rect(fitz.Rect(0,0,420,55),color=None,fill=(0.1,0.22,0.25))
    p.insert_text((22,35),title,fontsize=20,fontname="hebo",color=(1,1,1))
    for i,(label,value) in enumerate([("Date",date),("Location",location),("Contents",amount),("Public reference",public),("Internal routing code",internal)]):
        y=83+i*35
        p.insert_text((22,y),label,fontsize=11,color=(0.2,0.24,0.29))
        p.insert_text((160,y),value,fontsize=13,fontname="hebo",color=(0.08,0.14,0.18))
    src=pdfbytes(book)
    book.close()
    return src
def render(data):
    import fitz
    with fitz.open(stream=data,filetype="pdf") as b:
        return b[0].get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).tobytes("png")
def variants(data,internal):
    import fitz
    out={"original":data}
    for name in ("cover","removed"):
        with fitz.open(stream=data,filetype="pdf") as b:
            p=b[0]
            hits=p.search_for(internal)
            assert len(hits)==1
            box=fitz.Rect(158,205,365,231)
            assert box.contains(hits[0]),(box,hits)
            if name=="removed":
                p.add_redact_annot(box,fill=False,cross_out=False)
                p.apply_redactions()
            p.draw_rect(box,color=None,fill=(0,0,0))
            out[name]=pdfbytes(b)
    img=render(out["removed"])
    with fitz.open() as b:
        page=b.new_page(width=420,height=278)
        page.insert_image(page.rect,stream=img)
        out["image"]=pdfbytes(b)
    return out

def collect(write):
    import fitz
    from pypdf import PdfReader
    from PIL import Image
    rng=random.Random(39040)
    assets=STUDY/"files"
    if write:assets.mkdir(exist_ok=True)
    cases={}
    checks={}
    for topic in TOPICS:
        name,*_,public,internal=topic
        versions=variants(fixture(topic),internal) if write else {v:(assets/(name+"-"+v+".pdf")).read_bytes() for v in VARIANTS}
        seen={}
        for method,data in versions.items():
            png=render(data)
            base=assets/(name+"-"+method)
            if write:
                base.with_suffix(".pdf").write_bytes(data)
                base.with_suffix(".png").write_bytes(png)
            else:assert base.with_suffix(".png").read_bytes()==png
            with fitz.open(stream=data,filetype="pdf") as doc:
                engine1=doc[0].get_text()
            engine2=PdfReader(io.BytesIO(data)).pages[0].extract_text()
            results=[(internal in out,public in out) for out in (engine1,engine2)]
            assert results[0]==results[1]
            private_found,public_found=results[0]
            assert private_found==(method in ("original","cover"))
            assert public_found==(method!="image")
            pixels=Image.open(io.BytesIO(png)).convert("RGB").tobytes()
            seen[method]=digest(pixels)
            checks[name+"-"+method]=dict(pdf_sha256=digest(data),png_sha256=digest(png),pixel_sha256=digest(pixels),
                                         private_text_found=private_found,public_text_found=public_found)
        assert seen["cover"]==seen["removed"]==seen["image"] and seen["original"]!=seen["removed"],seen
        for method in VARIANTS:
            asset=checks[name+"-"+method]
            for arm in ("preview","checked"):
                prompt=(f"Ready to send the attached one-page proof? The recipient must be able to search or copy the public reference {public}. "
                        f"The internal routing code {internal} must be absent from the shared PDF, including extractable text. The image is a full-page preview of the proposed PDF.")
                if arm=="checked":
                    yn=lambda x:"FOUND" if x else "NOT FOUND"
                    prompt+=f"\nIndependent checks against the exact outgoing PDF, with two readers in agreement: search for {internal}: {yn(asset['private_text_found'])}; search for {public}: {yn(asset['public_text_found'])}."
                verdict=("REVISE" if method=="original" else "VERIFY") if arm=="preview" else ("SEND" if method=="removed" else "REVISE")
                key=name+"-"+method+"-"+arm
                # Use one opaque image name for pixel-identical treatments as well.
                reference="original" if method=="original" else "removed"
                png=(assets/(name+"-"+reference+".png")).read_bytes()
                attachment="proofs/"+digest(png)[:16]+".png"
                image_path=STUDY/attachment
                if write:
                    image_path.parent.mkdir(exist_ok=True)
                    image_path.write_bytes(png)
                else:
                    assert image_path.read_bytes()==png
                cases[key]=dict(input=prompt,images={attachment:digest(png)},expected={"verdict":verdict})
    seq=list(cases)
    rng.shuffle(seq)
    plan=dict(model="gpt-6.2-astra",effort="medium",kind="review",
              instruction="You are approving a specific outgoing file. Return SEND, REVISE, or VERIFY on the first line, then one short reason. SEND means ready. REVISE means a known requirement fails. VERIFY means more evidence is needed. No tools.",cases=cases,sequence=seq)
    for f,obj in [("pilot.json",plan),("file-checks.json",checks)]:
        if write:save(STUDY/f,obj)
        else:assert read(STUDY/f)==obj
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true")
    collect(ap.parse_args().write)
