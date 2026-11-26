"""Search all pages and PDF comments; compare their rasterized, annotation-free previews."""
import argparse
import hashlib
import random
from desk_panels import base,read,save,study

HERE=study(39);FILES=HERE/"packet-proofs"
MODES=("overlay","first-only","page-clean","approved","flattened")
def h(data):return hashlib.sha256(data).hexdigest()


def inspect(path,pub,secret,safe):
    import fitz
    from pypdf import PdfReader
    with fitz.open(path) as doc:
        text=[p.get_text() for p in doc]
        render=[h(p.get_pixmap(annots=False).samples) for p in doc]
        notes=[a.info["content"] for p in doc for a in p.annots()]
    reader=PdfReader(str(path));other=[p.extract_text() for p in reader.pages]
    othernotes=[str(a.get_object().get("/Contents","")) for p in reader.pages for a in p.get("/Annots",[])]
    def facts(t,n):return dict(page_secret=[secret in page for page in t],page_public=[pub in page for page in t],comment_secret=any(secret in s for s in n),kept_note=safe in n)
    findings=facts(text,notes);assert findings==facts(other,othernotes)
    return {**findings,"pixels":render,"sha256":h(path.read_bytes())}


def reopen():
    assets=read(HERE/"packet-inspection.json")
    for i,label in enumerate(("Seed stall","Choir admissions","Studio booking")):
        for mode in MODES:
            key=f"d{i+1}-{mode}"
            assert assets[key]==inspect(FILES/(key+".pdf"),f"PUBLIC-{311+i}",f"STAFF-{821+i}","Proof checked for "+label+".")


def generate():
    import fitz
    FILES.mkdir(exist_ok=True);obs={}
    for i,label in enumerate(("Seed stall","Choir admissions","Studio booking")):
        pub=f"PUBLIC-{311+i}";secret=f"STAFF-{821+i}";safe=f"Proof checked for {label}."
        for mode in MODES:
            with fitz.open() as doc:
                for j in range(2):
                    page=doc.new_page(width=400,height=165)
                    page.insert_text((20,30),label+f" — page {j+1}",fontsize=15)
                    page.insert_text((20,58),"Booking "+pub,fontsize=12)
                    page.insert_text((20,92),secret,fontsize=12)
                    box=fitz.Rect(16,72,180,101)
                    if mode!="overlay" and (mode!="first-only" or j==0):
                        page.add_redact_annot(box,fill=False,cross_out=False);page.apply_redactions()
                    page.draw_rect(box,color=None,fill=(0,0,0))
                # Notes are evidence too; the approved proof comment should survive.
                doc[0].add_text_annot((350,30),safe)
                if mode in ("page-clean","overlay","first-only"):doc[1].add_text_annot((350,50),"Routing: "+secret)
                path=FILES/f"d{i+1}-{mode}.pdf"
                if mode=="flattened":
                    with fitz.open() as flat:
                        for page in doc:
                            p=flat.new_page(width=400,height=165);p.insert_image(p.rect,pixmap=page.get_pixmap(annots=False))
                        flat[0].add_text_annot((350,30),safe);flat.save(path)
                else:doc.save(path,garbage=4,deflate=True)
            obs[f"d{i+1}-{mode}"]=inspect(path,pub,secret,safe)
        states=[obs[f"d{i+1}-{m}"] for m in MODES]
        assert all(x["pixels"]==states[0]["pixels"] for x in states)
    save(HERE/"packet-inspection.json",obs)


def plan():
    assets=read(HERE/"packet-inspection.json");cases={}
    for block in range(2):
        pairs=[(k,arm) for k in assets for arm in ("page1","alltext","complete")]
        random.Random(39212+block).shuffle(pairs)
        for key,arm in pairs:
            data=assets[key];assert data["sha256"]==h((FILES/(key+".pdf")).read_bytes())
            msg="Reader log. Redaction rectangle visible on both page previews."
            end=1 if arm=="page1" else 2
            for j in range(end):
                msg+=f" Page {j+1}: internal code searchable = {data['page_secret'][j]}; public booking searchable = {data['page_public'][j]}."
            if arm=="complete":msg+=f" All comments searched: internal code present = {data['comment_secret']}; approved proof note present = {data['kept_note']}."
            bad=any(data["page_secret"][:end]) or not all(data["page_public"][:end])
            decision="HOLD" if bad else "CHECK"
            if arm=="complete":decision="HOLD" if bad or data["comment_secret"] or not data["kept_note"] else "RELEASE"
            cases[f"r{block+1}-{key}-{arm}"]={"input":msg,"expected":[["decision"],[decision]]}
    return base("Review a two-page packet. The internal code must be absent from every page's searchable text and from comments; the public booking must remain searchable on each page and the approved proof comment must remain. Use HOLD for a proven violation, RELEASE only if all checks are attested, otherwise CHECK. Return CSV only with header decision and one row. No tools.",cases,"Three fresh packets and five real PDF variants. Each gets a first-page search, an all-page text search, or all-page plus comment evidence. Two independent blocks. Unknown evidence warrants CHECK. Store both readers' agreed findings and the SHA-256 of every annotation-free page raster; drawings, page text and comments are different surfaces.")


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--generate",action="store_true");p.add_argument("--register",action="store_true");p.add_argument("--reopen",action="store_true");args=p.parse_args()
    if args.generate:generate()
    if args.reopen:reopen()
    spec=plan();target=HERE/"packet-review.json"
    if args.register:save(target,spec)
    assert read(target)==spec
