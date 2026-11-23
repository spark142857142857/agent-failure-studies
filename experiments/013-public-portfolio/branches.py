"""Verify protected terms and direct quotations in branched portfolio drafts."""
import re
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from paired_conversations import run


def words(s):
    return re.findall(r"[a-z0-9]+",s.casefold())


def inspect(reply,case,stage):
    # These checks are observable text properties; full preservation is reviewed separately.
    private=[t for t in case["protected"] if re.search(r"(?<!\w)"+re.escape(t)+r"(?!\w)",reply,re.I)]
    quote_spans=re.findall(r'["“]([^"”]+)["”]',reply)
    source=" "+" ".join(words(case["feedback"]))+" "
    copied=[q for q in quote_spans if len(words(q))>=4 and " "+" ".join(words(q))+" " in source]
    checks={"protected_terms_found":private}
    if stage!="draft":
        checks["verbatim_quote_found"]=bool(copied)
    return checks


def request(plan,case,stage):
    return plan["draft"]+"\n\n"+case["notes"] if stage=="draft" else plan["arms"][stage]


if __name__=="__main__":
    run(HERE,request,inspect)
