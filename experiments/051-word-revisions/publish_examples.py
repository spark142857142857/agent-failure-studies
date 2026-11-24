"""Keep two actual saved files; replace Office account metadata with the project author."""
from pathlib import Path
import sys
import zipfile
from lxml import etree
from prepare import STUDY

EXAMPLES={"live":"02-seeds-second-top-live","descending":"02-seeds-second-top-descending"}


def publish(folder):
    dest=STUDY/"example"
    dest.mkdir(exist_ok=True)
    for label,observed in EXAMPLES.items():
        with zipfile.ZipFile(folder/(observed+".docx")) as src, zipfile.ZipFile(dest/(label+".docx"),"w") as out:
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
        with zipfile.ZipFile(folder/(observed+".docx")) as src, zipfile.ZipFile(dest/(label+".docx")) as out:
            assert set(out.namelist())==set(src.namelist())
            assert all(src.read(n)==out.read(n) for n in src.namelist() if not n.startswith("docProps/"))

if __name__=="__main__":
    publish(Path(sys.argv[1]))
