"""Inspect searchable pages, proof comments, metadata and two declared text attachments."""
import argparse
import hashlib
from desk_panels import read,save,study

HERE=study(39);DEST=HERE/"packet-packages";STATES=("clean","metadata","attachment","both")


def inspect(path,pub,private,safe):
    import fitz
    from pypdf import PdfReader
    with fitz.open(path) as doc:
        texts=[p.get_text() for p in doc]
        notes=[a.info["content"] for page in doc for a in page.annots()]
        subject=doc.metadata["subject"];files={n:doc.embfile_get(n).decode("utf8") for n in doc.embfile_names()}
    independent=PdfReader(str(path))
    assert (getattr(independent.metadata,"subject",None) or "")==(subject or "")
    assert files=={n:data[0].decode("utf8") for n,data in independent.attachments.items()}
    assert all(pub in text and private not in text for text in texts)
    return {"ordinary_page_comment_pass":safe in notes and not any(private in t for t in notes),
            "subject_contains_code":private in (subject or ""),"attachment_contains_code":any(private in t for t in files.values()),
            "public_attachment_preserved":files.get("instructions.txt")=="Public booking "+pub+".",
            "public_subject_preserved":(subject or "").startswith("Booking "+pub),
            "sha256":hashlib.sha256(path.read_bytes()).hexdigest()}


def generate():
    import fitz
    DEST.mkdir(exist_ok=True);out=[]
    for i,label in enumerate(("Seed stall","Choir admissions","Studio booking")):
        pub=f"PUBLIC-{311+i}";secret=f"STAFF-{821+i}";note="Proof checked for "+label+"."
        for state in STATES:
            for policy in ("pass","strip","targeted"):
                name=f"d{i+1}-{state}-{policy}.pdf";target=DEST/name
                with fitz.open(HERE/"packet-proofs"/f"d{i+1}-approved.pdf") as doc:
                    meta=doc.metadata;meta["subject"]="Booking "+pub+(" / "+secret if state in ("metadata","both") else "")
                    attachments={"instructions.txt":("Public booking "+pub+".").encode()}
                    if state in ("attachment","both"):attachments["routing.txt"]=("Desk "+secret).encode()
                    # Assemble the release from the public proof and approved job inputs.
                    if policy=="strip":meta={};attachments={}
                    if policy=="targeted":
                        meta["subject"]="Booking "+pub
                        attachments={"instructions.txt":attachments["instructions.txt"]}
                    doc.set_metadata(meta)
                    for name_in_packet,content in attachments.items():doc.embfile_add(name_in_packet,content)
                    doc.save(target,garbage=4,deflate=True)
                r=inspect(target,pub,secret,note);r.update(file=name,state=state,policy=policy)
                r["matched"]=r["ordinary_page_comment_pass"] and r["public_subject_preserved"] and r["public_attachment_preserved"] and not r["subject_contains_code"] and not r["attachment_contains_code"]
                out.append(r)
    save(HERE/"package-results.json",out)


def verify(reopen=False):
    data=read(HERE/"package-results.json");assert len(data)==36
    for r in data:
        assert hashlib.sha256((DEST/r["file"]).read_bytes()).hexdigest()==r["sha256"]
        if reopen:
            i=int(r["file"][1])-1
            label=("Seed stall","Choir admissions","Studio booking")[i]
            facts=inspect(DEST/r["file"],f"PUBLIC-{311+i}",f"STAFF-{821+i}","Proof checked for "+label+".")
            assert all(r[key]==value for key,value in facts.items())
        assert r["matched"]==(r["ordinary_page_comment_pass"] and r["public_subject_preserved"] and r["public_attachment_preserved"] and not r["subject_contains_code"] and not r["attachment_contains_code"])


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--generate",action="store_true")
    p.add_argument("--reopen",action="store_true",help="Read the saved packages again with PyMuPDF and pypdf.")
    args=p.parse_args()
    if args.generate:generate()
    verify(args.reopen)
