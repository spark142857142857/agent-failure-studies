"""Register a controlled transfer panel for the ordering of swap and roster statements."""
import argparse
from relay import HERE,read,write

def panel():
    s=next(HERE.parent.glob("1041-*"))
    source=read(s/"reader-pilot.json")
    question=source["cases"]["crossed"]["input"].split("\n\nFrom this handover,")[1]
    pairs=[("Rae","Bo"),("Ivy","Noor"),("Ash","Cal"),("Dev","Ali")]
    variants={
        "down-first":"{op} is down to open and {cl} to close. The swap was approved this morning. Please update the printed roster, which still shows the previous assignments.",
        "now-first":"{op} is now assigned to open and {cl} to close. The swap was approved this morning. Please update the printed roster, which still shows the previous assignments.",
        "down-last":"The swap was approved this morning. The printed roster still shows the previous assignments. On the updated roster, {op} is down to open and {cl} to close.",
        "now-last":"The swap was approved this morning. The printed roster still shows the previous assignments. On the updated roster, {op} is now assigned to open and {cl} to close."}
    cases={}
    for n,(op,cl) in enumerate(pairs,1):
        for v,t in variants.items():
            k=f"pair{n}-{v}"
            cases[k]={"input":"Message received:\n"+t.format(op=op,cl=cl)+"\n\nFrom this handover,"+question,
                      "expected":{"format":"json","value":{"opening":op,"closing":cl}}}
    return s,dict(model=source["model"],effort=source["effort"],kind=source["kind"],instruction=source["instruction"],
                  sequence=list(cases),cases=cases,design="Four new name pairs crossed with phrase and placement of the current assignments. All are controlled messages written after discovery. The author-to-reader transfer uses the separate reader-transfer batch.")
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");args=ap.parse_args()
    folder,p=panel()
    if args.write:write(folder/"phrase-position.json",p)
    else:assert read(folder/"phrase-position.json")==p
