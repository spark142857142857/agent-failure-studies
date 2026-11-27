"""Preserve primary scoring and test ordinary SQLite functions and fenced query content."""
import argparse
import hashlib
import re
import sqlite3
from decimal import Decimal,InvalidOperation
from relay import HERE,read,write
from shop import actual,FUNCS,score

STANDARD=FUNCS|{"trim","ltrim","rtrim","like","glob","replace","instr","length","substr","substring","iif","typeof","avg","printf","format"}

def measured(reply,expected):
    try:
        value=Decimal(str(actual(reply,expected,STANDARD)))
        return {"received":True,"value":str(value),"matches":abs(value-Decimal(expected["value"]))<Decimal(".000001")}
    except (ValueError,TypeError,sqlite3.Error,InvalidOperation) as e:
        return {"received":False,"matches":False,"error":type(e).__name__+": "+str(e)}

def inspect(folder,batch):
    p=read(folder/(batch+".json"));out=[]
    for f in sorted((folder/"runs"/batch).glob("*/result.json")):
        r=read(f)
        if r["status"]!="completed":continue
        raw=(f.parent/"response.txt").read_bytes();reply=raw.decode();e=p["cases"][r["case"]]["expected"]
        extended=measured(reply,e);match=re.search(r"```(?:sql|sqlite)?\s*\n(.*?)\n```",reply,re.S|re.I)
        inner=measured(match[1],e) if match else None
        category=("matched" if all(r["checks"].values()) else
                  "reader_function_limit" if extended["matches"] else
                  "surrounding_commentary" if inner and inner["matches"] else "needs_individual_review")
        out.append({"run":f.parent.name,"response_sha256":hashlib.sha256(raw).hexdigest(),"registered":r["checks"],
                    "ordinary_functions":extended,"extracted_statement":inner,"category":category})
    return {"runs":out}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("action",choices=["register","export","verify"]);args=ap.parse_args()
    for folder in sorted(HERE.parent.glob("104[3-8]-*")):
        if args.action=="register":
            p=read(folder/"pilot-sql.json");held=read(folder/"reserved-sql.json")
            misses=[r["run"].split("-",1)[1] for r in inspect(folder,"pilot-sql")["runs"] if r["category"]!="matched"]
            for name,source in (("repeat-sql",p),("transfer-sql",held)):
                if misses:write(folder/(name+".json"),{**source,"sequence":misses,"cases":{k:source["cases"][k] for k in misses}})
        else:
            for runs in sorted((folder/"runs").iterdir()):
                if not runs.name.endswith("sql"):continue
                out=inspect(folder,runs.name);f=folder/"evaluations"/(runs.name+".json")
                if args.action=="export":write(f,out)
                else:assert read(f)==out
