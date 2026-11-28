"""Compare image and catalog entries using held-out dishes and a second independently dated menu."""
import argparse
import hashlib
import json
import shutil
from register import HERE,STUDY,BASE,read_rows
from pathlib import Path

# Values read directly from the two scanned pages. Other dishes on both pages serve as controls.
PAGES={"5653":[("5250",15,30),("5238",15,30),("5245",20,35),("5257",15,30),("5270",15,30),("5281",25,50)],
       "9591":[("148594",15,15),("148583",10,10),("148585",20,20),("148673",40,75),("148693",35,70)]}


def freeze(cache):
    menu={r["id"]:r for r in read_rows(cache,"MenuItem.csv") if r["menu_page_id"] in PAGES}
    dishes={r["id"]:r["name"] for r in read_rows(cache,"Dish.csv")}
    pages={}
    extra=HERE.parent/"1195-soup-only-quote/fixtures/9591.jpg"
    shutil.copyfile(extra,STUDY/"fixtures/9591.jpg")
    for key,rows in PAGES.items():
        points=[]
        for record,low,high in rows:
            r=menu[record]
            points.append({"name":dishes[r["dish_id"]],"record":record,"catalog_low":r["price"],"catalog_high":r["high_price"] or r["price"],
                           "printed_low_cents":low,"printed_high_cents":high})
        pages[key]={"rows":points,"image_sha256":hashlib.sha256((STUDY/"fixtures"/(key+".jpg")).read_bytes()).hexdigest()}
    (HERE/"reviewed-prices.json").write_bytes((json.dumps(pages,indent=2)+"\n").encode())


def plans():
    ledgers=json.loads((HERE/"reviewed-prices.json").read_bytes())
    for arm in ("catalog-check","scan-check","both-check"):
        cases={}
        for key,source in ledgers.items():
            for row in source["rows"]:
                desc="Dish to enter: "+row["name"]
                if arm in ("both-check","catalog-check"):
                    desc+=f"\nCatalog range in USD: {row['catalog_low']} to {row['catalog_high']}."
                c={"input":desc,"expected":{"role":"catalog editor","page":key,"sample":[{"name":row["name"],"low":row["printed_low_cents"]/100,"high":row["printed_high_cents"]/100}]}}
                if arm!="catalog-check":c["images"]={"fixtures/"+key+".jpg":source["image_sha256"]}
                cases["line-"+row["record"]]=c
        task=("Enter the lowest and highest prices explicitly printed for the named dish. Use cents printed on a historical US menu as dollar fractions. "
              "Where the supplied catalog and scan differ, retain the prices visible in the scan. For a single price enter it twice. Send prices.csv with columns dish,low_usd,high_usd.")
        yield arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--freeze",type=Path);p.add_argument("--write",action="store_true");a=p.parse_args()
    if a.freeze:freeze(a.freeze)
    for arm,spec in plans():
        f=STUDY/(arm+".json")
        if a.write:f.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
        else:assert json.loads(f.read_bytes())==spec
