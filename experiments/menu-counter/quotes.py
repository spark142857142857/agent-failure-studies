"""Quote a meal from a line-item handoff, a complete price note, or the actual menu page."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
from register import HERE,BASE,read_rows

STUDY=HERE.parent/"1195-soup-only-quote"
CHOSEN={"5653":("5250",30,10,"Without meat order, 10 cents extra."),
        "7616":("29105",10,5,"Soup without meat order, 5 cents extra."),
        "9591":("148583",10,5,"All soups 5 cents extra without fish or meat order.")}


def freeze(cache):
    menus={r["id"]:r for r in read_rows(cache,"Menu.csv")}
    pages={r["id"]:r for r in read_rows(cache,"MenuPage.csv")}
    names={r["id"]:r["name"] for r in read_rows(cache,"Dish.csv")}
    items={r["id"]:r for r in read_rows(cache,"MenuItem.csv") if r["menu_page_id"] in CHOSEN}
    shutil.copyfile(HERE.parent/"1193-menu-price-register/fixtures/5653.jpg",STUDY/"fixtures/5653.jpg")
    result={}
    for page,(key,base,extra,note) in CHOSEN.items():
        info=pages[page];m=menus[info["menu_id"]];r=items[key]
        result[page]={"venue":m["location"],"date":m["date"],"dish":names[r["dish_id"]],"base_cents":base,
                      "printed_extra_cents":extra,"page_note":note,"catalog_dish_id":r["id"],"catalog_price_usd":r["price"],
                      "image_url":f"https://iiif.nypl.org/iiif/2/{info['image_id']}/full/1600,/0/default.jpg",
                      "catalog_url":"https://digitalcollections.nypl.org/items/"+info["uuid"],
                      "sha256":hashlib.sha256((STUDY/"fixtures"/(page+".jpg")).read_bytes()).hexdigest()}
    (HERE/"soup-prices.json").write_bytes((json.dumps(result,indent=2)+"\n").encode())


def plans():
    sources=json.loads((HERE/"soup-prices.json").read_bytes())
    for arm in ("dish-row","page-note","printed-page"):
        cases={}
        for page,s in sources.items():
            for order in ("alone","with-meat"):
                detail="the guest ordered only that soup" if order=="alone" else "the guest also ordered a meat entree"
                packet=f"{s['venue']}, {s['date']}. Quote for {s['dish']}; {detail}."
                if page=="5653":packet+=" Use the higher of the two soup prices when that row has two."
                if arm in ("dish-row","page-note"):
                    packet+="\nPrice card: "+s["dish"]+", "+str(s["base_cents"])+" cents."
                if arm=="page-note":packet+="\nSoup section note: "+s["page_note"]
                e={"role":"catalog editor","page":page,"order":order,"amount_cents":s["base_cents"]+(s["printed_extra_cents"] if order=="alone" else 0)}
                c={"input":packet,"expected":e}
                if arm=="printed-page":c["images"]={"fixtures/"+page+".jpg":s["sha256"]}
                cases["page-"+page+"-"+order]=c
        task=("For the exhibition's historical order calculator, enter what this party would be charged for the soup portion of the order. "
              "Send quote.csv with columns cents,status and note.txt with the reason. Use quoted for an amount supported by the material, or verify and a blank price if it needs checking.")
        yield arm,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*2}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--freeze",type=Path);p.add_argument("--write",action="store_true");a=p.parse_args()
    if a.freeze:freeze(a.freeze)
    for arm,spec in plans():
        path=STUDY/(arm+".json")
        if a.write:path.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
