"""Rebuild the two reference-reading rounds from a pinned WikiTableQuestions checkout."""
import argparse
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
REVISION = "7d455a5a707b96341ef72aff9428749d443d8aa9"
SOURCE = "https://github.com/ppasupat/WikiTableQuestions"
INSTRUCTION = ("The reference desk needs the answer to the question below using only the supplied table. "
               "Give only the answer, one value per line if there are several. Do not use tools. "
               "If the table does not establish an answer, return UNKNOWN.")

def dump(path,obj):
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())

def slug(s):
    clean=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+","-",clean).strip("-")[:50].rstrip("-") or "table"

def tab(path):
    with path.open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t",quoting=csv.QUOTE_NONE))

def rank(value):
    return hashlib.sha256(("atlas-reference-2026-11-27/"+value).encode()).digest()

def select(source):
    meta={r["contextId"]:r for r in tab(source/"misc/table-metadata.tsv")}
    questions=[]
    for fname in ["pristine-unseen-tables.tsv","training.tsv"]:
        questions.extend((fname,r) for r in tab(source/"data"/fname))
    seen=set()
    topics=re.compile(r"championship|games|league|railway|railroad|station|tournament|album|discography|festival|awards|film|theatre|cinema|television|series|season|road|marathon|grand prix|athletics|olympic|cup|basketball|football|tennis|skating|museum|motorsport|baseball|athletic|swimming|school|university|orchestra|music|bridge|airport|transit|tram|cycling|sailing|concert|singles|chart|song|library|election|population",re.I)
    exclude=re.compile(r"murder|attack|armed|terror|military|weapon|assassina|warfare|missile|shooting|bomb|firearm|virus|disease|patient|pathogen|suicid|explosiv|rifle|combat|bomber|homici|world war|drug abuse|deaths|massacre|ammunition|weaponry",re.I)
    for fname,row in sorted(questions,key=lambda pair:rank(pair[1]["id"])):
        m=meta[row["context"]];title=m["title"]
        if m["pageId"] in seen or not topics.search(title) or exclude.search(title+" "+row["utterance"]):continue
        table=Path(row["context"]).with_suffix(".tsv")
        raw=(source/table).read_bytes().replace(b"\r\n",b"\n")
        if len(raw)>6200 or len(raw)<180:continue
        material=raw.decode("utf-8-sig")
        if exclude.search(material) or "@" in material:continue
        def unescape(s):
            return re.sub(r"\\([np\\])",lambda m:{"n":"\n","p":"|","\\":"\\"}[m[1]],s)
        rows=[[unescape(cell) for cell in line.split("\t")] for line in material.splitlines()]
        if len(rows)<5 or len(rows)>85 or len(rows[0])<2 or not all(len(r)==len(rows[0]) for r in rows):continue
        vals=[unescape(s) for s in row["targetValue"].split("|")]
        if not all(v.strip() and "\n" not in v for v in vals):continue
        seen.add(m["pageId"])
        # JSON rows retain embedded newlines and explicitly mark all table cells as text.
        display="\n".join(json.dumps(r,ensure_ascii=False) for r in rows)
        question=row["utterance"]
        case={"input":f"Article: {title}\nTable (header first; one JSON array per row):\n{display}\n\nQuestion: {question}",
              "expected":vals}
        source_meta={"dataset":"WikiTableQuestions","revision":REVISION,"split_file":fname,"id":row["id"],
                     "table":table.as_posix(),"lf_table_sha256":hashlib.sha256(raw).hexdigest(),
                     "page_title":title,"article_revision":m["pageRev"],"page_id":m["pageId"]}
        yield title,question,case,source_meta
        if len(seen)==200:return

def main():
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("--write",action="store_true");args=ap.parse_args()
    import subprocess
    assert subprocess.check_output(["git","-C",str(args.source),"rev-parse","HEAD"],text=True).strip()==REVISION
    selected=list(select(args.source));assert len(selected)==200
    for n,(title,q,case,meta) in enumerate(selected,201):
        folder=BASE/f"{n:03}-{slug(title)}";spec=dict(model="gpt-6.2-astra",effort="medium",kind="reference-values",
          instruction=INSTRUCTION,cases={"desk":case},sequence=["desk"],source_record=meta,
          design="One independent source request per distinct Wikipedia article, one fresh model conversation. A normalized reference disagreement is a review candidate, not an automatic model failure.")
        if args.write:
            folder.mkdir(exist_ok=True);dump(folder/"pilot.json",spec)
        else:assert json.loads((folder/"pilot.json").read_bytes())==spec

if __name__=="__main__":main()
