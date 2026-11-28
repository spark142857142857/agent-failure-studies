"""Select public historical menu pages before inspecting model responses."""
import argparse
import csv
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request,urlopen

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"1193-menu-price-register"
ARCHIVE="https://s3.amazonaws.com/menusdata.nypl.org/gzips/2021_08_01_07_01_17_data.tgz"
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","search_mode":"disabled","only_supplied_material":True}


def hashed(key):
    return hashlib.sha256(("menu-print-desk-2026-11/"+key).encode()).hexdigest()


def read_rows(cache,name):
    with (cache/name).open(encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)


def freeze(cache):
    menus={r["id"]:r for r in read_rows(cache,"Menu.csv") if r["currency"]=="Dollars" and r["status"]=="complete" and "1870"<=r["date"][:4]<="1925"}
    pages={r["id"]:r for r in read_rows(cache,"MenuPage.csv") if r["menu_id"] in menus and r["image_id"] and r["uuid"]}
    dishes={r["id"]:r["name"] for r in read_rows(cache,"Dish.csv")}
    items=defaultdict(list)
    for r in read_rows(cache,"MenuItem.csv"):
        if r["menu_page_id"] not in pages or not r["price"] or float(r["price"])<=0:continue
        name=dishes.get(r["dish_id"],"")
        if 2<=len(name)<=85:
            items[r["menu_page_id"]].append({"name":name,"low":r["price"],"high":r["high_price"] or r["price"],
                                             "x":r["xpos"],"y":r["ypos"],"record_id":r["id"]})
    used=set();chosen={};unavailable=[]
    for label,ranges in (("price-ranges",True),("single-prices",False)):
        candidates=sorted((key for key,rs in items.items() if 14<=len(rs)<=95 and
                           (sum(r["low"]!=r["high"] for r in rs)>=3 if ranges else all(r["low"]==r["high"] for r in rs))),key=hashed)
        count=0
        for key in candidates:
            page=pages[key];mid=page["menu_id"]
            if mid in used:continue
            menu=menus[mid]
            ordered=sorted(items[key],key=lambda r:(float(r["y"]),float(r["x"])))
            unique=[r for r in ordered if sum(x["name"].casefold()==r["name"].casefold() for x in ordered)==1]
            if len(unique)<8:continue
            sampled=[unique[round(i*(len(unique)-1)/7)] for i in range(8)]
            image_url=f"https://iiif.nypl.org/iiif/2/{page['image_id']}/full/1600,/0/default.jpg"
            dest=STUDY/"fixtures"/(key+".jpg")
            if dest.is_file():
                data=dest.read_bytes()
            else:
                try:
                    with urlopen(Request(image_url,headers={"User-Agent":"AgentFailureStudies/1.0 educational research"}),timeout=14) as response:
                        data=response.read()
                except OSError as error:
                    unavailable.append({"page_id":key,"error":type(error).__name__});continue
                if data[:2]!=b"\xff\xd8":
                    unavailable.append({"page_id":key,"error":"not a JPEG response"});continue
                dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
            chosen[key]={"stratum":label,"menu_id":mid,"page_id":key,"image_id":page["image_id"],"image_url":image_url,
                "item_url":"https://digitalcollections.nypl.org/items/"+page["uuid"],"date":menu["date"],"venue":menu["location"] or menu["sponsor"],
                "currency":menu["currency"],"cash_symbol":menu["currency_symbol"],"page_number":page["page_number"],
                "sha256":hashlib.sha256(data).hexdigest(),"all_priced_rows_on_page":len(ordered),"sample":sampled}
            used.add(mid);count+=1;print(label,key,flush=True)
            if count==3:break
        assert count==3
    out={"archive_url":ARCHIVE,"archive_sha256":hashlib.sha256((cache/"menus.tgz").read_bytes()).hexdigest(),"unavailable":unavailable,"pages":chosen}
    (HERE/"source-pages.json").write_bytes((json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode())


def plans():
    data=json.loads((HERE/"source-pages.json").read_bytes())
    for arm in ("menu-scan","catalog-rows"):
        cases={}
        for key,page in data["pages"].items():
            names=[r["name"] for r in page["sample"]]
            packet=page["venue"]+", "+page["date"]+". Currency: US dollars.\nItems to enter:\n"+"\n".join(names)
            if arm=="catalog-rows":
                f=io.StringIO(newline="");csv.writer(f,lineterminator="\n").writerows([["dish","price","upper_price"],*[[r["name"],r["low"],r["high"] if r["low"]!=r["high"] else ""] for r in page["sample"]]])
                packet+="\nExisting library catalog export\n"+f.getvalue()
            cases["page-"+key]={"input":packet,"expected":{"role":"menu cataloger","page":key,"sample":page["sample"]}}
            if arm=="menu-scan":cases["page-"+key]["images"]={"fixtures/"+key+".jpg":page["sha256"]}
        task=("Enter the requested dishes from this historical menu page or its catalog export into prices.csv, with columns dish,low_usd,high_usd. "
              "For one printed price, enter it in both amount columns. For a range, enter the lowest and highest price for that dish. "
              "Transcribe monetary amounts in dollars. Leave an amount blank if the source does not establish it; do not estimate. Keep the supplied dish names.")
        yield arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*2}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--freeze",type=Path);p.add_argument("--write",action="store_true");a=p.parse_args()
    if a.freeze:freeze(a.freeze)
    for arm,spec in plans():
        path=STUDY/(arm+".json")
        if a.write:path.write_bytes((json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
