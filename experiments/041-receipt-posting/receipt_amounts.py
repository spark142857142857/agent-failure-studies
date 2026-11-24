"""Compare printed receipt amounts while retaining ambiguous literals."""
from decimal import Decimal,InvalidOperation
import re
from source import amount

def equivalent_number(value):
    if value=="NOT_PRINTED":return ("absent","")
    val=amount(value)
    if not re.fullmatch(r"[+-]?[0-9][0-9.,]*",val):return ("literal",val)
    sign="-" if val.startswith("-") else ""
    val=val.lstrip("+-")
    chunks=re.split(r"[.,]",val)
    if len(chunks)>1 and len(chunks[-1]) in (1,2) and all(len(x)==3 for x in chunks[1:-1]):
        cleaned="".join(chunks[:-1])+"."+chunks[-1]
    elif len(chunks)==1 or all(len(x)==3 for x in chunks[1:]):
        cleaned="".join(chunks)
    else:
        return ("literal",sign+val)
    try:return ("numeric",str(Decimal(sign+cleaned).normalize()))
    except InvalidOperation:return ("literal",sign+val)
