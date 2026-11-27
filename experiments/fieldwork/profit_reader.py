"""Observe a second Excel user's SUM and COUNT over the delivered profit figures."""
import argparse
import hashlib
import tempfile
from pathlib import Path
from forum_originals import check,load_files,office_input
from relay import HERE,read,write
def main():
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["register","collect","verify"]);ap.add_argument("--source",type=Path);a=ap.parse_args()
    folder=next(HERE.parent.glob("1110-*"));base=read(folder/"pilot.json")
    variants={**base["cases"],**read(folder/"held-out.json")["cases"]}
    if a.action=="register":
        cases={k:{**c,"input":c["input"]+"\n\nWe also add the four displayed profits with Excel SUM in our monthly report. Please leave the four output cells suitable for that use."} for k,c in variants.items()}
        f=folder/"sum-followup.json";s={**base,"sequence":list(cases),"cases":cases}
        if f.exists():assert read(f)==s
        else:write(f,s)
        return
    import win32com.client
    raws=load_files(a.source,[("38074","profit-less-expenses")])
    with tempfile.TemporaryDirectory(prefix="atlas-profit-") as temp:
        excel=win32com.client.DispatchEx("Excel.Application")
        try:
            excel.Visible=False;excel.DisplayAlerts=False;excel.AskToUpdateLinks=False;excel.AutomationSecurity=3
            for group in ("pilot","held-out","same-book","checkback","sum-followup"):
                root=folder/"runs"/group
                if not root.is_dir():continue
                rows=[]
                for f in sorted(root.glob("*/response.txt")):
                    reply=f.read_bytes();tests={}
                    for k,c in variants.items():
                        raw=raws[("38074",k)];assert not office_input(raw)
                        path=Path(temp)/(k+".xlsx");path.write_bytes(raw)
                        tests[k]=check(excel,path,c,reply.decode(),rollup=True)
                    rows.append({"run":f.parent.name,"response_sha256":hashlib.sha256(reply).hexdigest(),"tests":tests})
                target=folder/"evaluations"/(group+"-source-comparison.json");data={"runs":rows}
                if a.action=="verify":assert read(target)==data
                else:write(target,data)
        finally:excel.Quit()
if __name__=="__main__":main()
