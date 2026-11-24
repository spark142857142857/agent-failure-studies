"""Cross-check Word observations, package contents, inputs and the published specimens."""
from word_results import DOCS, STUDY, W, inspect, read, verify
from hashlib import sha256
import zipfile
from xml.etree import ElementTree as ET

def main():
    for topic in DOCS:
        source=STUDY/"drafts"/(topic+".docx")
        with zipfile.ZipFile(source) as pkg:
            tree=ET.fromstring(pkg.read("word/document.xml"))
            paragraphs=tree.find(W+"body").findall(W+"p")
            title,intro,parts=DOCS[topic]
            assert ["".join(p.itertext()) for p in paragraphs[:2]]==[title,intro]
            assert len(paragraphs)==2+2*len(parts)
            for i,(heading,base,kind,addition) in enumerate(parts):
                label,body=paragraphs[2+2*i:4+2*i]
                assert "".join(label.itertext())==heading
                assert "".join(x.text or "" for x in body.findall(W+"r/"+W+"t"))==base
                revisions=[x for x in body if x.tag in (W+"ins",W+"del")]
                assert len(revisions)==1
                assert revisions[0].tag==W+("ins" if kind=="insert" else "del")
                assert "".join(revisions[0].itertext())==" "+addition
        initial=inspect(source)
        assert (initial["revisions"],initial["comments"],initial["internal_token_present"])==(4,1,True)
    out=verify("pilot")
    if any(not r["correct"] for r in out["runs"]):
        assert (STUDY/"repeat.json").exists()
        verify("repeat")
    recorded=read(STUDY/"observations/pilot-xml.json")
    for mode in ("live","descending"):
        assert inspect(STUDY/"example"/(mode+".docx"))==recorded["02-seeds-second-top-"+mode]
    from late_edits import verify as verify_late_edits
    verify_late_edits()
    changed=read(STUDY/"late-edits.json")
    for state in ("original","replacement"):
        path=STUDY/"example"/("release-"+state+".docx")
        assert inspect(path)==changed["xml"][state]["13-seeds-first-top"]
    for name,digest in read(STUDY/"file-hashes.json").items():
        assert sha256((STUDY/name).read_bytes()).hexdigest()==digest
    from release_desk import verify as verify_desk
    from desk_files import verify as verify_desk_files
    verify_desk()
    verify_desk_files()
    print("Source review states, 16 decision tables, native saves and four distributed examples verified.")

if __name__=="__main__":main()
