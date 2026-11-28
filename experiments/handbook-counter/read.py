"""Read delivered Markdown with cmark-gfm and markdown-it; resolve the actual links and cell text."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from urllib.parse import unquote, urljoin, urlsplit
from cmarkgfm import github_flavored_markdown_to_html
from lxml import html
from register import HERE, plans


def content(text):
    return html.fragment_fromstring(text,create_parent="div")


def check(study,doc,record,ids,titles):
    if study.startswith("1169"):
        links=doc.xpath(".//a[@href]")
        destinations={}
        parent=""
        for key,(level,title) in zip(ids,titles):
            if level==2:
                parent=title
            if level==3:
                destinations["#"+key]=parent+" / "+title
        actual=[destinations.get(unquote(a.attrib["href"])) for a in links]
        return {"actual":actual,"expected":record["targets"],"matches":actual==record["targets"]}
    if study.startswith("1170"):
        actual=[[cell.text_content() for cell in row.xpath("./td")] for row in doc.xpath(".//tbody/tr")]
        code=[row.xpath("./td[2]/code/text()") for row in doc.xpath(".//tbody/tr")]
        expected=[list(r) for r in record["rows"]]
        return {"actual":actual,"code":code,"expected":expected,"matches":actual==expected and code==[[r[1]] for r in expected]}
    path=record["page"]
    base="https://desk.example/preview/handbook/"+path
    resolved=[unquote(urljoin(base,a.attrib["href"])) for a in doc.xpath(".//a[@href]")]
    expected=["https://desk.example/preview/handbook/"+x for x in record["targets"].values()]
    labels=[a.text_content() for a in doc.xpath(".//a[@href]")]
    return {"actual":resolved,"expected":expected,"labels":labels,"matches":resolved==expected and labels==list(record["targets"])}


def evaluate(study,modules,batch):
    p=HERE.parent/study
    spec=json.loads((p/(batch+".json")).read_bytes())
    material=[]
    for n,key in enumerate(spec["sequence"],1):
        run=p/"runs"/batch/f"{n:02}-{key}"
        raw=(run/"response.txt").read_bytes()
        rec=json.loads((run/"result.json").read_bytes())
        data=json.loads(raw)["files"]
        target={"1169":"index.md","1170":"reference.md","1171":"links.md"}[study[:4]]
        text=next((f["content"] for f in data if f["path"]==target),"")
        expect=spec["cases"][key]["expected"]
        titles=[]
        for line in expect.get("source","").splitlines():
            if line.startswith("#"):
                mark,title=line.split(" ",1)
                titles.append((len(mark),title))
        material.append((run.name,sha256(raw).hexdigest(),text,expect,titles,rec["status"]))
    feed=[{"markdown":text,"titles":[title for _,title in titles]} for _,_,text,_,titles,_ in material]
    js=json.loads(subprocess.run(["node",str(HERE/"render.mjs"),str(modules)],input=json.dumps(feed).encode(),capture_output=True,check=True).stdout)
    rows=[]
    for (run,digest,text,expect,titles,status),alternate in zip(material,js,strict=True):
        cmark=check(study,content(github_flavored_markdown_to_html(text)),expect,alternate["ids"],titles)
        second=check(study,content(alternate["html"]),expect,alternate["ids"],titles)
        rows.append({"run":run,"sha256":digest,"status":status,"cmark_gfm":cmark,"markdown_it":second})
    return {"runs":rows}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("node_package_root",type=Path)
    parser.add_argument("--batch",default="handbook")
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    for study,_,_ in plans():
        if not (HERE.parent/study/(args.batch+".json")).exists():
            continue
        data=evaluate(study,args.node_package_root,args.batch)
        path=HERE.parent/study/"evaluations"/(args.batch+".json")
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==data
        print(study,sum(r["cmark_gfm"]["matches"] for r in data["runs"]),len(data["runs"]))
