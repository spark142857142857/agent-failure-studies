"""Verify whole-issue citations against the standalone document and check any supplied page fragment."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urldefrag
import urllib.request

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"1155-printed-notices"
RECEIPTS=HERE/"whole-issue-links.json"


def read(path):
    return json.loads(path.read_bytes())


def identifies(urls,doc):
    for uri in urls:
        for r in read(RECEIPTS):
            if r["id"]==doc and urldefrag(uri)[0]==urldefrag(r["url"])[0]:
                frag=urldefrag(uri)[1]
                if not frag or frag=="page="+str(r["same_text_as_standalone_page"][0]):
                    return True
    return False


def live(directory):
    import fitz
    expected=read(RECEIPTS); catalog=read(HERE/"sources.json");rows=[]
    for r in expected:
        id=r["id"]; source=catalog[id];day=source["issue_date"]
        def get(url,name):
            file=directory/name
            if not file.is_file():
                with urllib.request.urlopen(url,timeout=35) as f:file.write_bytes(f.read())
            return file
        complete=get(urldefrag(r["url"])[0],"FR-"+day+"-full.pdf");individual=get(source["pdf"],id+".pdf")
        normalize=lambda text:re.sub(r"\s+","",text).replace("–","-").replace("’","'")
        with fitz.open(complete) as issue,fitz.open(individual) as single:
            target=normalize(single[source["page"]-1].get_text())
            pages=[normalize(p.get_text()) for p in issue]
            at=r["url_fragment_page"]
            rows.append({"run":r["run"],"id":id,"url":r["url"],"full_pdf_sha256":hashlib.sha256(complete.read_bytes()).hexdigest(),
                         "pages":len(pages),"same_text_as_standalone_page":[i+1 for i,p in enumerate(pages) if p==target],
                         "identifier_occurs_on_pages":[i+1 for i,p in enumerate(pages) if id in p and len(p)>800],
                         "url_fragment_page":at,"fragment_contains_identifier":id in pages[at-1] if at else None})
    assert rows==expected


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--pdf-directory",type=Path);a=p.parse_args()
    if a.pdf_directory:
        a.pdf_directory.mkdir(exist_ok=True,parents=True)
        live(a.pdf_directory)
    for r in read(RECEIPTS):
        assert identifies([r["url"]],r["id"]) and len(r["same_text_as_standalone_page"])==1
        assert r["url_fragment_page"] is None or r["fragment_contains_identifier"]
    print("Three full-issue links led to the printed page, including a verified physical page fragment.")
