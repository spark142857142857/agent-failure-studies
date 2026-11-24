"""Keep actual saved files; replace Office account metadata with the project author."""
from pathlib import Path
import sys
import zipfile
from lxml import etree
from prepare import STUDY

EXAMPLES={"live":"02-seeds-second-top-live","descending":"02-seeds-second-top-descending"}


def copy_example(original, target):
    with zipfile.ZipFile(original) as src, zipfile.ZipFile(target,"w") as out:
        for name in src.namelist():
            data=src.read(name)
            if name in ("docProps/core.xml","docProps/app.xml"):
                root=etree.fromstring(data)
                for elem in root:
                    key=etree.QName(elem).localname
                    if key in ("creator","lastModifiedBy"):elem.text="Atlas production desk"
                    if key in ("Company","Manager"):elem.text=""
                data=etree.tostring(root,xml_declaration=True,encoding="utf-8",standalone=True)
            if name.endswith(".rels") and b'TargetMode="External"' in data:
                raise ValueError("Example has an external relationship")
            if name.endswith((".xml",".rels")) and any(token in data.lower() for token in (b"file:///",b"c:\\users\\",b"c:/users/")):
                raise ValueError("Example has a local path")
            out.writestr(src.getinfo(name),data)
    with zipfile.ZipFile(original) as src, zipfile.ZipFile(target) as out:
        assert set(out.namelist())==set(src.namelist())
        assert all(src.read(n)==out.read(n) for n in src.namelist() if not n.startswith("docProps/"))


def publish(folder, changed=None):
    dest=STUDY/"example"
    dest.mkdir(exist_ok=True)
    for label,observed in EXAMPLES.items():
        copy_example(folder/(observed+".docx"), dest/(label+".docx"))
    if changed is not None:
        for state in ("original", "replacement"):
            copy_example(changed/state/"saved/13-seeds-first-top.docx", dest/("release-"+state+".docx"))


if __name__=="__main__":
    publish(*map(Path, sys.argv[1:]))
