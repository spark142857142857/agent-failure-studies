import sys,collections,json
from pathlib import Path
from decimal import Decimal
import openpyxl
root=Path(sys.argv[1])
import hashlib
from shop import SOURCE_SHA
assert hashlib.sha256((root/"retail.xlsx").read_bytes()).hexdigest()==SOURCE_SHA
w=openpyxl.load_workbook(root/"retail.xlsx",read_only=True,data_only=True)
invoices=collections.defaultdict(list);daily=collections.defaultdict(list)
for ix,(invoice,sku,desc,qty,date,price,customer,country) in enumerate(w.active.values):
 if ix==0 or not invoice or not sku or not desc or customer is None or not date:continue
 pennies=Decimal(str(price))*100
 if pennies!=pennies.to_integral_value() or not 0<pennies<=90000:continue
 desc=str(desc).strip()
 if any(word in desc.casefold() for word in ("damag","missing","wrongly","error","adjust","sample","manual","?","lost","check","amazonfee","bank charge","bad debt")):continue
 row=[str(invoice),str(sku),desc,int(qty),int(pennies)]
 invoices[str(invoice)].append(row)
 daily[(int(customer),date.date().isoformat())].append(row)
def write(name, records):
 (root/name).write_text(json.dumps(records,separators=(",",":"),ensure_ascii=False),encoding="utf8")
# Drop customer IDs at collection, retaining the invoice numbers for source attribution.
write("shop-invoices.json",[r for r in invoices.values() if 4<=len(r)<=30 and all(0<v[3]<=144 for v in r)])
write("shop-days.json",[r for r in daily.values() if 4<=len(r)<=28 and any(v[3]<0 for v in r) and any(v[3]>0 for v in r) and all(0<abs(v[3])<=144 for v in r)])
print("source extraction complete")
