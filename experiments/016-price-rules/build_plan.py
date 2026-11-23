"""Build equivalent prose and table cases and exact integer cost keys from price cards."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def costs(card,quantity):
    values={}
    for name,fixed,size,rate in card["options"]:
        if card["type"]=="subscription":
            total=fixed+max(0,quantity-size)*rate
        else:
            packs=(quantity+size-1)//size
            total=fixed+packs*rate
        values[name]=total
    return values


def make_plan(cards):
    plan={"model":"gpt-6.2-astra","effort":"medium","kind":"ranges",
      "instruction":"I want a reusable rule for choosing the lowest total price at every integer quantity in the stated range. Choose one listed option for the whole order or month. At equal total price, prefer the option listed first. Give inclusive ranges in CSV with header from,to,option and the exact option labels. Cover every quantity once. Adjacent quantities with the same answer may be combined. Work from the price card without tools. Return only CSV.",
      "cases":{},"sequence":[]}
    for i,card in enumerate(cards):
        lower,upper=card["range"]
        labels=[row[0] for row in card["options"]]
        best=[]
        for q in range(lower,upper+1):
            values=costs(card,q)
            best.append([k for k in labels if values[k]==min(values.values())])
        common=f'{card["name"]}. Range: {lower} to {upper} {card["unit"]}. All prices are in won.\n'
        if card["type"]=="subscription":
            common+="A monthly fixed fee is paid once. The included quantity is covered by the fee. Only units beyond it are charged at the extra-unit rate.\n"
            header="option | fixed fee | included units | price per extra unit"
            phrase="{0}: fixed fee {1} won, includes {2} units, then {3} won per extra unit."
        else:
            common+="Buy whole packs from one shop. Buy enough to meet the required quantity; leftover pieces are allowed. Delivery is charged once per order.\n"
            header="option | delivery fee | pieces per pack | price per pack"
            phrase="{0}: delivery {1} won, each whole pack has {2} pieces and costs {3} won."
        table=header+"\n"+"\n".join(" | ".join(map(str,row)) for row in card["options"])
        prose="\n".join(phrase.format(*row) for row in card["options"])
        for style in (("table","prose") if i%2==0 else ("prose","table")):
            key=card["id"]+"-"+style
            plan["sequence"].append(key)
            plan["cases"][key]={"input":common+(table if style=="table" else prose),
                                "expected":{"first":lower,"options":labels,"best":best}}
    return plan


if __name__=="__main__":
    p=make_plan(json.loads((HERE/"tariffs.json").read_text()))
    (HERE/"pilot.json").write_bytes((json.dumps(p,indent=2)+"\n").encode("utf-8"))
