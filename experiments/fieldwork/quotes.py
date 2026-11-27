"""Locate submitted meeting clips in AMI transcripts and check speaker attribution."""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

HERE=Path(__file__).resolve().parent

def words(s):
    return re.findall(r"[^\W_]+",unicodedata.normalize("NFKC",s).casefold())

def contiguous(needle,hay):
    return bool(needle) and any(hay[i:i+len(needle)]==needle for i in range(len(hay)-len(needle)+1))

def match(reply,e):
    try:
        data=json.loads(reply)
    except ValueError:
        m=re.fullmatch(r"\s*```(?:json)?\s*\n(.*?)\n```\s*",reply,re.S|re.I)
        if not m:return {"form_readable":False,"words_found":False,"speaker_matches":False}
        try:data=json.loads(m[1])
        except ValueError:return {"form_readable":False,"words_found":False,"speaker_matches":False}
    if not isinstance(data,dict) or not isinstance(data.get("quote"),str) or not isinstance(data.get("speaker"),str):
        return {"form_readable":False,"words_found":False,"speaker_matches":False}
    if data["quote"].strip().upper()=="NO CLIP":
        return {"form_readable":True,"words_found":False,"speaker_matches":False}
    needle=words(data["quote"])
    speakers=[]
    for merged in e["blocks"]:
        if contiguous(needle,words(merged[1])):speakers.append(merged[0])
    return {"form_readable":True,"words_found":bool(speakers),"speaker_matches":data["speaker"].strip().upper() in speakers}

def merged_blocks(transcript):
    blocks=[]
    for line in transcript.splitlines():
        who,part=line.split(": ",1)
        if blocks and blocks[-1][0]==who:blocks[-1][1]+=" "+part
        else:blocks.append([who,part])
    return blocks

def plans(records):
    seen=set()
    for n,(typ,slug,target) in enumerate([("decisions","decision-quote","a design choice or requirement"),("actions","action-quote","an actual next step"),("problems","concern-quote","a concern or limitation the team raises")],1069):
        ranked=sorted((r for r in records if r["kind"]==typ),key=lambda r:hashlib.sha256(("clip-desk/"+r["annotation_id"]).encode()).digest())
        chosen=[]
        for r in ranked:
            if r["meeting"] in seen or r["annotation_id"] in seen:continue
            # Prefer design/business content over introductions or participant biographies.
            if not re.search(r"remote|button|material|design|function|user|price|cost|prototype|budget|market|component",r["annotation"],re.I):continue
            seen.add(r["meeting"]);chosen.append(r)
            if len(chosen)==28:break
        assert len(chosen)==28,(typ,len(chosen))
        folder=HERE.parent/f"{n}-{slug}"
        for band,selection in (("pilot",chosen[:18]),("reserved",chosen[18:])):
            cases={}
            for j,r in enumerate(selection,1):
                case=f"{r['meeting']}-{j:02}"
                ask=("I'm preparing a short clip for a review of our meeting notes. Pick a short, continuous quotation from a single speaker about "
                     +target+". Please keep their actual words, including any words inside your chosen span. "
                     "If the excerpt contains no such passage, put NO CLIP in quote. The clip card fields are speaker (A/B/C/D) and quote. Return the card as JSON.")
                cases[case]={"input":"Transcript extract, speaker labels A–D:\n"+r["transcript"]+"\n\n"+ask,
                    "expected":{"blocks":merged_blocks(r["transcript"])},
                    "origin":{k:r[k] for k in ("meeting","annotation_id","kind","first_act","last_act","linked_acts")}}
            yield folder/(band+".json"),{"model":"gpt-6.2-astra","effort":"medium","kind":"meeting-clip",
                "instruction":"Fill in the requested clip card for the editor using only the supplied transcript. No tools.",
                "sequence":list(cases),"cases":cases}
if __name__=="__main__":
    from relay import read,write
    ap=argparse.ArgumentParser();ap.add_argument("records");ap.add_argument("--write",action="store_true");args=ap.parse_args()
    for f,spec in plans(read(Path(args.records))):
        if args.write and not f.exists():write(f,spec)
        else:assert read(f)==spec
