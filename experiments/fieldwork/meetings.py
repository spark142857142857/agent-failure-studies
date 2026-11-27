"""Recover contiguous, speaker-labelled extracts around linked AMI summary statements."""
import argparse
import collections
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from relay import HERE,read,write
SHA="b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d"
ID="{http://nite.sourceforge.net/}id"
BLOCK=re.compile(r"@|https?:|\b(?:bomb|weapon|missile|attack|gun|ammunition|rifle|suicide|patient|password|email address|telephone number|home address)\b",re.I)

def xml(z,path):
    return ET.fromstring(z.read(path))

def materials(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SHA
    with zipfile.ZipFile(source) as z:
        for path in sorted(z.namelist()):
            if not re.fullmatch(r"abstractive/(?:ES|IS|TS)\d+[a-d]\.abssumm\.xml",path):continue
            meeting=path.split("/")[1].split(".")[0]
            linkpath=f"extractive/{meeting}.summlink.xml"
            if linkpath not in z.namelist():continue
            links=collections.defaultdict(list)
            for item in xml(z,linkpath):
                pointers={e.get("role"):e.get("href","").split("#id(")[-1].rstrip(")") for e in item}
                if set(pointers)>={"abstractive","extractive"}:
                    links[pointers["abstractive"]].append(pointers["extractive"])
            turns={}
            for speaker in "ABCD":
                wordpath=f"words/{meeting}.{speaker}.words.xml";actpath=f"dialogueActs/{meeting}.{speaker}.dialog-act.xml"
                if wordpath not in z.namelist() or actpath not in z.namelist():continue
                allwords=list(xml(z,wordpath));idx={w.get(ID):i for i,w in enumerate(allwords)}
                for a in xml(z,actpath):
                    words=[]
                    for e in a:
                        if not e.tag.endswith("}child"):continue
                        ids=re.findall(r"#?id\(([^)]+)\)",e.get("href",""))
                        if not ids or ids[0] not in idx or ids[-1] not in idx:continue
                        words.extend(w for w in allwords[idx[ids[0]]:idx[ids[-1]]+1] if w.tag=="w" and w.text)
                    if not words or "starttime" not in words[0].attrib:continue
                    text=" ".join(w.text for w in words)
                    text=re.sub(r" ([.,!?;:])",r"\1",text).replace(" '","'")
                    turns[a.get(ID)]=(float(words[0].get("starttime")),speaker,text)
            ordered=sorted(turns.items(),key=lambda v:v[1][0]);indices={k:i for i,(k,v) in enumerate(ordered)}
            for section in xml(z,path):
                if section.tag not in ("decisions","actions","problems"):continue
                for sentence in section:
                    sid=sentence.get(ID);claim=(sentence.text or "").strip()
                    if not claim or BLOCK.search(claim):continue
                    evidence=sorted(indices[t] for t in links[sid] if t in indices)
                    if not evidence or evidence[-1]-evidence[0]>42:continue
                    selected=ordered[max(0,evidence[0]-6):evidence[-1]+7]
                    lines=[f"{speaker}: {text}" for _,(_,speaker,text) in selected]
                    transcript="\n".join(lines)
                    if not 300<=len(transcript)<=6500 or BLOCK.search(transcript):continue
                    yield {"meeting":meeting,"annotation_id":sid,"kind":section.tag,"annotation":claim,
                           "first_act":selected[0][0],"last_act":selected[-1][0],"transcript":transcript,
                           "linked_acts":[ordered[i][0] for i in evidence]}

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("output",type=Path);args=ap.parse_args()
    write(args.output,list(materials(args.source)))
