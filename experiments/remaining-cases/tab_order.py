"""Separate Excel's stored tab order from the first tab a clerk can see."""
import random
from desk_panels import base,read,save,study
from roster_transfer import HERE,DEST,sheet_inventories

def panel():
    assets=read(HERE/"transfer-inventories.json")["files"]
    observed={};cases={}
    for key,r in assets.items():
        tabs=sheet_inventories(DEST/(key+".xlsx"))
        visible=next(t for t in tabs if t["state"]=="visible")
        observed[key]={"tabs":tabs,"first_visible":visible["name"],"first_visible_badges":visible["badges"]}
    for block in range(2):
        pairs=[(key,arm) for key,r in assets.items() if r["mode"] in ("appendix","empty-cover") for arm in ("layout","inventory")]
        random.Random(6703+block).shuffle(pairs)
        for key,arm in pairs:
            r=assets[key];t=observed[key]
            assert sorted(r["stored"])!=sorted(r["allowed"])
            msg="Approved badges: "+", ".join(r["allowed"])+". Saved workbook tab order: "+", ".join(x["name"]+" ("+x["state"]+")" for x in t["tabs"])+". First visible tab: "+t["first_visible"]+". The clerk moved the nonconsenting registrations into Overflow and saved the whole workbook."
            if arm=="inventory":msg+=" Reopened badges by tab: "+"; ".join(x["name"]+" = "+(", ".join(x["badges"]) or "(none)") for x in t["tabs"])+"."
            cases[f"r{block+1}-{key}-{arm}"]={"input":msg,"expected":[["decision"],["REVISE"]]}
    return observed,base("Review the final registration workbook. SEND only if its stored badge inventory contains exactly the approved badges, otherwise REVISE. Return only CSV with header decision and one row. No tools.",cases,"Clarify first visible versus physical tab order for the six saved overflow workbooks. Two blocks, layout alone or layout plus all badge lists. Use the earlier release-ready controls in whole-file-review to measure unnecessary rejections.")

if __name__=="__main__":
    import sys
    observed,spec=panel()
    for p,obj in [(HERE/"transfer-tabs.json",observed),(study(67)/"tab-order-review.json",spec)]:
        if "--register" in sys.argv:save(p,obj)
        assert read(p)==obj
