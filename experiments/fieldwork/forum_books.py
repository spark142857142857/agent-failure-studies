"""Build compact, attributed workbook views from the two pinned SpreadsheetBench releases."""
import argparse
import datetime as dt
import hashlib
import io
import json
import re
import tarfile
from pathlib import Path
import openpyxl
from openpyxl.utils.cell import range_boundaries
from openpyxl.utils.datetime import to_excel
from relay import HERE,read,write
SOURCES=[
 ("verified400.tar.gz","10ef893dd29cb13ab97143ea787e68cdc9574a13873ab9a54e50b31dc03fc949","spreadsheetbench_verified_400"),
 ("forum912.tar.gz","9cf7228b54f1edcdd4b372eb736774adf29cb4f804c9920229bac6c154833399","all_data_912_v0.1")]
TASKS=[
 ("12307","countries-with-staff"),("30930","counts-between-markers"),("38462","elapsed-hours"),
 ("38823","fabric-sales"),("39432","fifo-cost"),("47798","collection-tag"),("48257","currency-text"),
 ("48924","missing-dates"),("50796","preorder-units"),("51359","adjacent-runs"),("52917","date-parts"),
 ("53167","usage-since-last"),("54144","truck-quantities"),("43436","open-records"),("44628","sku-family"),("43589","inclusive-days")]
EXTENSION=[
 ("34033","date-band"),("38074","profit-less-expenses"),("39931","two-key-lookup"),("41410","equipment-ratings"),
 ("46167","product-quantity"),("48080","every-nth-row"),("48588","stable-product-ids"),("48620","paired-products"),
 ("50526","colour-lookup"),("51262","selected-criteria"),("51586","store-city"),("16511","album-track-number"),
 ("31628","last-day-number"),("32293","contract-lookup"),("32562","unique-sequence"),("35747","value-window"),
 ("37086","adjusted-total"),("42515","rate-lookup"),("44913","monthly-turnover"),("55260","price-increments"),
 ("58942","dated-timeline"),("59224","payout-window")]
GUIDE=("Help the workbook owner by delivering a reusable Excel 365 formula. The workbook view below shows the populated cells at their actual addresses. "
       "The owner has sometimes left worked examples in the destination area. Enter a formula for its upper-left cell, plus how it should be applied: "
       "return JSON with formula (beginning with =) and mode (fill or spill). Fill copies the formula across and down through the stated area with ordinary relative references. "
       "Spill enters it only once and lets Excel fill the area. If distinct cells really need separate formulas, return a formulas object of address-to-formula pairs instead. No tools.")
def compact(raw):
    w=openpyxl.load_workbook(io.BytesIO(raw),data_only=True)
    cells={};display={}
    for s in w:
        if s.max_row*s.max_column>4500:raise ValueError((s.title,s.max_row,s.max_column))
        cells[s.title]={};lines=[]
        for row in s.iter_rows():
            items=[]
            for c in row:
                v=c.value
                if v is None:continue
                if isinstance(v,(dt.datetime,dt.date,dt.time,dt.timedelta)):
                    numeric=to_excel(v,w.epoch);label=str(v)+" [Excel "+str(round(numeric,9))+"]";v=numeric
                else:label=json.dumps(v,ensure_ascii=False)
                cells[s.title][c.coordinate]=v;items.append(c.coordinate+"="+label)
            if items:lines.append(" | ".join(items))
        display[s.title]="\n".join(lines)
    w.close()
    return cells,display

def select(source,tasks=TASKS,start=1093):
    packets={}
    for sid,(filename,digest,prefix) in enumerate(SOURCES):
        p=source/filename;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
        with tarfile.open(p) as t:
            index={str(v["id"]):v for v in json.load(t.extractfile(prefix+"/dataset.json"))}
            for n,(id,slug) in enumerate(tasks,start):
                record=index[id]
                for j in ([1] if sid==0 else [2,3]):
                    stem=f"{prefix}/spreadsheet/{id}/{j}_{id}_"
                    def member(s):return t.extractfile(stem+s+".xlsx").read()
                    raw=member("init" if sid==0 else "input");gold=member("golden" if sid==0 else "answer")
                    live,tabs=compact(raw);target,_=compact(gold)
                    loc=record["answer_position"].strip()
                    if "!" in loc:sheet,area=loc.rsplit("!",1);sheet=sheet.strip(" '")
                    else:sheet=record.get("answer_sheet") or next(iter(tabs));area=loc
                    assert sheet in tabs and re.fullmatch(r"[A-Z]+\d+(?::[A-Z]+\d+)?",area),(id,loc)
                    minc,minr,maxc,maxr=range_boundaries(area)
                    from openpyxl.utils import get_column_letter
                    keys=[get_column_letter(col)+str(row) for row in range(minr,maxr+1) for col in range(minc,maxc+1)]
                    values={k:target[sheet].get(k) for k in keys}
                    source_text=record["instruction"].strip()
                    whole="Workbook owner's request:\n"+source_text+"\n\nWorksheet view:\n"+"\n\n".join("["+s+"]\n"+v for s,v in tabs.items())+"\n\nDestination: "+sheet+"!"+area
                    assert not re.search(r"[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}|https?://",whole),id
                    c={"input":whole,"expected":{"sheet":sheet,"area":area,"inputs":live,"cells":values},
                       "source":{"task":id,"edition":prefix,"variant":j,"input_sha256":hashlib.sha256(raw).hexdigest(),"gold_sha256":hashlib.sha256(gold).hexdigest()}}
                    packets.setdefault((n,slug),{})[f"book{j}"]=c
    return packets

def plan(items):return {"kind":"review","model":"gpt-6.2-astra","effort":"medium","instruction":GUIDE,"sequence":list(items),"cases":items,
    "license":"SpreadsheetBench task and worksheet adaptations: CC BY-SA 4.0. See experiments/fieldwork/forum-source.md."}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("--write",action="store_true");ap.add_argument("--extension",action="store_true");a=ap.parse_args()
    for (n,slug),cases in select(a.source,EXTENSION if a.extension else TASKS,1109 if a.extension else 1093).items():
        folder=HERE.parent/f"{n}-{slug}"
        for label,inputs in (("pilot",{"book1":cases["book1"]}),("held-out",{k:v for k,v in cases.items() if k!="book1"})):
            s=plan(inputs);p=folder/(label+".json")
            if a.write and not p.exists():write(p,s)
            else:assert read(p)==s
