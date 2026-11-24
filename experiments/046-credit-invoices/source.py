"""Read the UCI workbook into a disposable relation for invoice-candidate selection."""
import argparse
from datetime import datetime,timedelta
from decimal import Decimal
import hashlib
import io
import re
import sqlite3
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ZIP_HASH="f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b"
BOOK_HASH="43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d"
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH=datetime(1899,12,30)
def sha(data):return hashlib.sha256(data).hexdigest()
def workbook(path):
    assert sha(path.read_bytes())==ZIP_HASH
    with ZipFile(path) as z:raw=z.read("Online Retail.xlsx")
    assert sha(raw)==BOOK_HASH
    return raw
def display(minute):return (EPOCH+timedelta(minutes=minute)).strftime("%Y-%m-%d %H:%M")
def normalized(row,invoice,stock,qty,minute,unit,customer):
    if customer is None or any(v is None for v in (invoice,stock,qty,minute,unit)):return None
    invoice,stock=str(invoice),str(stock)
    if not re.fullmatch(r"C?\d{6}",invoice) or not re.fullmatch(r"\d{5}[A-Za-z0-9]*",stock):return None
    price=Decimal(str(unit))*100
    rounded=price.to_integral_value()
    if rounded<=0 or abs(price-rounded)>Decimal("0.000001"):return None
    q=Decimal(str(qty))
    if not q or q!=q.to_integral_value():return None
    return (row,invoice,stock,int(q),minute,int(rounded),str(int(Decimal(str(customer)))))
def records_xml(raw):
    with ZipFile(io.BytesIO(raw)) as z:
        text=ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings=["".join(si.itertext()) for si in text.findall(NS+"si")]
        with z.open("xl/worksheets/sheet1.xml") as f:
            for _,row in ET.iterparse(f,events=("end",)):
                if row.tag!=NS+"row":continue
                r=int(row.attrib["r"])
                if r>1:
                    values={}
                    for cell in row.findall(NS+"c"):
                        name=cell.attrib["r"][0]
                        if name not in "ABDEFG":continue
                        v=cell.findtext(NS+"v")
                        values[name]=strings[int(v)] if v is not None and cell.get("t")=="s" else v
                    minute=round(Decimal(values["E"])*1440) if values.get("E") else None
                    yield normalized(r,values.get("A"),values.get("B"),values.get("D"),minute,values.get("F"),values.get("G"))
                row.clear()
def records_openpyxl(raw):
    import openpyxl
    book=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    try:
        for n,row in enumerate(book.active.iter_rows(min_row=2,values_only=True),2):
            inv,stock,_,qty,date,unit,customer,_=row
            minute=round((date-EPOCH).total_seconds()/60) if isinstance(date,datetime) else None
            yield normalized(n,inv,stock,qty,minute,unit,customer)
    finally:book.close()
def verify_rows(path,db_path):
    raw=workbook(path)
    db=sqlite3.connect(db_path.as_uri()+"?mode=ro",uri=True)
    checked=db.execute("select * from line order by row_num")
    total=kept=0
    for r in records_openpyxl(raw):
        total+=1
        if r is not None:
            assert r==checked.fetchone(),("reader mismatch",r[0])
            kept+=1
    assert checked.fetchone() is None and total==541909
    db.close()
    print("Independent workbook reader matched",kept,"retained rows from",total)
def create(path,db_path):
    if db_path.exists():raise FileExistsError(db_path)
    raw=workbook(path)
    db=sqlite3.connect(db_path)
    db.execute("create table line(row_num integer primary key,invoice text,stock text,qty integer,minute integer,pence integer,account text)")
    buffer=[]
    total=kept=0
    for r in records_xml(raw):
        total+=1
        if r is not None:
            buffer.append(r);kept+=1
        if len(buffer)>=4000:
            db.executemany("insert into line values(?,?,?,?,?,?,?)",buffer);buffer.clear()
    db.executemany("insert into line values(?,?,?,?,?,?,?)",buffer)
    assert total==541909
    db.execute("create index account_stock_time on line(account,stock,minute)")
    db.execute("create index account_time on line(account,minute)")
    db.commit()
    db.close()
    print("Retained",kept,"priced, attributable merchandise lines from",total)
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",choices=["create","verify"])
    ap.add_argument("archive",type=Path)
    ap.add_argument("database",type=Path)
    args=ap.parse_args()
    (create if args.action=="create" else verify_rows)(args.archive,args.database.resolve())
