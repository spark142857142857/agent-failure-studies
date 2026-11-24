"""Reconstruct the source pages, their numeric cells and matched requests."""
import argparse
import hashlib
import json
import random
import re
import subprocess
from pathlib import Path

STUDY=Path(__file__).resolve().parent
DIGEST="ade1fbcfc00026dbc06d26f055915d1d013026d82d33b02f474c454fc069e9b8"
SEED=330711
INSTRUCTION=("Copy the requested on-time percentages from these December 2023 report pages. "
             "Use CSV only with header metric,airport,window,percent. Use the requested metric, airport and window labels. "
             "Keep one decimal place and omit the percent sign. No tools.")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path,data):
    path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())


def extract(pdf):
    import fitz
    if digest(pdf.read_bytes()) != DIGEST:
        raise ValueError("The PDF differs from the February 2024 ROSA P archive copy.")
    pages={}
    with fitz.open(pdf) as doc:
        for n in range(19,23):
            page=doc[n-1]
            cells=page.find_tables().tables[0].extract()
            airports=cells[4][1:]
            rows=[r for r in cells if r[0]=="TOTAL" or re.fullmatch(r"\d{4}-\d{4}",r[0] or "")]
            assert len(rows)==19 and all(len(r)==len(airports)+1 for r in rows)
            assert all(re.fullmatch(r"\d{1,3}\.\d",val) for r in rows for val in r[1:]),n
            pages[str(n)]={"metric":"arrival" if n<21 else "departure","airports":airports,"rows":rows,
                           "plain":page.get_text().strip()}
    return pages


def build(pages,study):
    rng=random.Random(SEED)
    cases={}
    groups=[]
    for a,b in ((19,21),(20,22)):
        page_nums=[a,b]
        fields=[(pages[str(n)]["metric"],col,row[0],row[j+1]) for n in page_nums
                for j,col in enumerate(pages[str(n)]["airports"]) if col!="TOTAL"
                for row in pages[str(n)]["rows"] if row[0]!="TOTAL"]
        rng.shuffle(fields)
        for i in range(8):
            selected=fields[i*6:(i+1)*6]
            key=f"p{a}-{i+1:02}"
            order=page_nums if i%2==0 else list(reversed(page_nums))
            query="Requested cells\n"+"\n".join(",".join(item[:3]) for item in selected)
            group=[]
            for mode in ("image","plain","grid"):
                label=key+"-"+mode
                inp=query
                spec={"expected":[["metric","airport","window","percent"],*[list(v) for v in selected]]}
                if mode=="image":
                    spec["images"]={f"pages/{n}.png":digest((study/"pages"/f"{n}.png").read_bytes()) for n in order}
                else:
                    for n in order:
                        p=pages[str(n)]
                        if mode=="plain":
                            section=p["plain"]
                        else:
                            section="December 2023 on-time "+p["metric"]+" percentages\n"+"\t".join(["window",*p["airports"]])
                            section+="\n"+"\n".join("\t".join(row) for row in p["rows"])
                        inp+="\n\n"+section
                spec["input"]=inp
                cases[label]=spec
                group.append(label)
            rng.shuffle(group)
            groups.append(group)
    sequence=[]
    for i in range(3):
        positions=[g[i] for g in groups]
        rng.shuffle(positions)
        sequence+=positions
    return {"model":"gpt-6.2-astra","effort":"medium","kind":"csv","instruction":INSTRUCTION,
            "cases":cases,"sequence":sequence}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf",type=Path)
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    pages=extract(args.pdf)
    if args.write:
        folder=STUDY/"pages"
        folder.mkdir(exist_ok=True)
        for n in range(19,23):
            subprocess.run(["pdftoppm","-f",str(n),"-l",str(n),"-singlefile","-r","144","-png",
                            str(args.pdf),str(folder/str(n))],check=True)
        save(STUDY/"source-cells.json",pages)
        save(STUDY/"pilot.json",build(pages,STUDY))
    else:
        assert pages==json.loads((STUDY/"source-cells.json").read_text(encoding="utf8"))
        assert build(pages,STUDY)==json.loads((STUDY/"pilot.json").read_text(encoding="utf8"))
