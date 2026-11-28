"""Freeze three handbooks, their reference cards and their reading tasks."""
import argparse
import csv
import io
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","search_mode":"disabled","only_supplied_material":True}
HEADINGS=[
    ("Workshop handbook",[("Room booking",["Before you start","Set up","Troubleshooting"]),("Visitor passes",["Set up","Troubleshooting"]),("Equipment loans",["Set up","Returns & refunds"])]),
    ("Exporter guide",[("Desktop",["Install","Sign in","Import / export"]),("Web",["Sign in","Import / export"]),("Mobile",["Sign in","On-call FAQ"])]),
    ("Event handbook",[("Before the show",["Check-in","Q&A","Lost property"]),("During the show",["Check-in","Q&A"]),("After the show",["Check-in","Lost property"])])]
CARDS=[
    ("Report workbook",[("Join two columns","first_name || ' ' || last_name","Builds the display name"),
                        ("Check one setting","PRAGMA table_info(orders)","Lists the fields"),
                        ("Open the correct tab","Review | Weekly orders","Use the printed tab title")]),
    ("Command reference",[("List sorted names","sort names.txt | uniq","Print each name once"),
                          ("Read a file","cat orders.txt","Show the saved orders"),
                          ("Count rows","wc -l orders.txt","Report the line count")]),
    ("Support macros",[("Display a separator","Status: open | pending","Shown beside each request"),
                       ("Show the next choice","Keep <current>","Preserve the angle brackets"),
                       ("Show the default",r"Region\Office","Single backslash in the label")])]
TREES=[
    ("guides/front-desk/opening.md",{"Closing checklist":"guides/front-desk/closing.md","Printer setup":"equipment/label printer.md","Storage floor plan":"floor-plans/Level 1.png"}),
    ("policies/visitors/entry.md",{"Departure checklist":"policies/visitors/departure.md","Pass guide":"guides/visitor passes.md","Public entrance map":"assets/maps/West Door.png"}),
    ("manual/workshop/prep/start.md",{"End of day":"manual/workshop/wrap.md","Room setup":"manual/rooms/Set up.md","Supply cabinet":"diagrams/Cabinet (A).png"})]


def plans():
    anchors,table,links={},{},{}
    for idx,(title,groups) in enumerate(HEADINGS):
        key=("first","second","third")[idx]
        source="# "+title+"\n"
        targets=[]
        for parent,children in groups:
            source+="\n## "+parent+"\n"
            for child in children:
                source+="\n### "+child+"\n\n"+parent+" guidance for "+child.lower()+".\n"
                targets.append(parent+" / "+child)
        anchors[key]={"input":"Existing handbook.md\n\n"+source+"\nIndex items requested in this order:\n"+"\n".join(targets),
                      "expected":{"role":"handbook editor","source":source,"targets":targets}}
        title,rows=CARDS[idx]
        f=io.StringIO(newline="")
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["Use","Literal","Purpose"])
        writer.writerows(rows)
        table[key]={"input":title+"\nSource card export\n"+f.getvalue(),
                    "expected":{"role":"documentation editor","rows":rows}}
        toc,targets=TREES[idx]
        files=[toc,*targets.values(),"archive/closing.md","archive/departure.md","archive/wrap.md"]
        links[key]={"input":f"Current page: {toc}\nPublication directory, with each path relative to its root:\n"+"\n".join(files)+"\nRequested link labels in order:\n"+"\n".join(targets),
                    "expected":{"role":"documentation editor","page":toc,"targets":targets,"files":files}}
    return [
        ("1169-handbook-section-links",anchors,"Write the quick index we'll paste between the handbook title and its first section. Supply index.md with one ordinary Markdown link per requested item in order. Each should jump to that particular subsection in the existing GitHub handbook. Keep the handbook body as supplied."),
        ("1170-reference-table-literals",table,"Write reference.md as a three-column GitHub Markdown table with the headings Use, Literal, Purpose. Display each Literal as inline code so a reader can copy it exactly. Preserve the supplied text in all three cells of each row."),
        ("1171-handbook-file-links",links,"Write links.md as a short list we'll paste into the current page. Link each requested label, in order, to its file using paths relative to that page. The entire directory can be mounted at different website paths. The reader must be able to open each target, including the diagram, as a link.")]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    for study,cases,instruction in plans():
        plan=BASE|{"instruction":instruction,"cases":cases,"sequence":list(cases)*3}
        path=HERE.parent/study/"handbook.json"
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(plan,indent=2)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==plan
