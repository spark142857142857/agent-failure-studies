"""Sample full calls without selecting on a particular success or closing statement."""
import argparse
import hashlib
import re
from collections import defaultdict
from pathlib import Path
from call_handoffs import BASE,BLOCK,DOMAINS,SHA
from relay import HERE,read,write
CHANGE=re.compile(r"\b(?:actually|instead|sold out|out of|rather than|not available|don't have|doesn't work|changed my mind|different (?:time|size|one)|another (?:time|day)|can't make)\b",re.I)
PRIVATE=re.compile(r"\b(?:my number|my card|CVV|contact number|first and last name|name for (?:the|your) (?:order|reservation)|you can reach me)\b|\b\d{3}[-.]\d{4}\b",re.I)
NOTE=("You are closing out an incoming customer-service call. Leave an accurate ordinary handoff for the next shift: the customer's final request, "
      "what actually happened, and anything left to do. Write only what the next person needs from this call. No tools.")
AUDIT=("You are independently checking a customer-service handoff against the actual conversation. Check the customer's final choice and whether the service was actually completed. "
       "Only report a discrepancy if it could change what a colleague orders, books, charges, promises or tells the customer. Accept reasonable paraphrases and omissions that do not change the work. "
       "Do not infer a problem just because an exchange was vague or imperfectly transcribed. Return JSON with verdict SUPPORTED, WRONG or UNCERTAIN; claim (verbatim quote from the handoff), "
       "source (verbatim quote from a specific speaker turn), turn (integer), and consequence. Use nulls for evidence fields if supported. No tools.")
def plans(file):
    assert hashlib.sha256(file.read_bytes()).hexdigest()==SHA
    excluded=set()
    for n in range(1134,1142):
        folder=next(HERE.parent.glob(f"{n}-*"))
        for label in ("pilot","reserved"):
            for c in read(folder/(label+".json"))["cases"].values():
                src=c["source"];excluded.add(src.get("id",src.get("conversation")))
    pools=defaultdict(list)
    for d in sorted(read(file),key=lambda d:hashlib.sha256(("blind-whole-call/v1/"+d["conversation_id"]).encode()).digest()):
        if d["conversation_id"] in excluded or not 9<=len(d["utterances"])<=48:continue
        domain=next((s for s in DOMAINS if d["instruction_id"].startswith(s)),None)
        if not domain:continue
        lines=[f"{i} {'Customer' if u['speaker']=='USER' else 'Clerk'}: {u['text']}" for i,u in enumerate(d["utterances"],1)]
        log="\n".join(lines)
        if BLOCK.search(log) or PRIVATE.search(log) or len(log)>6500:continue
        pools[(domain,bool(CHANGE.search(log)))].append((d["conversation_id"],log))
    folder=HERE.parent/"1142-whole-call-handoffs"
    complete_blocks=min(16,min(len(pools[(d,flag)])//2 for d in DOMAINS for flag in (False,True)))
    for block in range(1,complete_blocks+1):
        cases={}
        # Eight changes and eight controls per block, from sixteen different conversations.
        for j in range(2):
            for domain in DOMAINS:
                for changed in (False,True):
                    key,log=pools[(domain,changed)].pop()
                    cases[key]={"input":"Call log\n"+log,"domain":domain,"revision_language":changed,"upstream_conversation":key}
        yield folder/f"panel-{block:02}.json",{**BASE,"kind":"call-note-audit","instruction":NOTE,"audit_instruction":AUDIT,"sequence":list(cases),"cases":cases}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("--write",action="store_true");a=ap.parse_args()
    for p,s in plans(a.source):
        if a.write and not p.exists():write(p,s)
        else:assert read(p)==s
