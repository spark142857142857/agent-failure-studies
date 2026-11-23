"""Check the frozen month answers independently using integer tenths and SQL grouping."""
import csv
import json
import sqlite3
from pathlib import Path


def verify():
    here = Path(__file__).resolve().parent
    with (here/"source.csv").open(encoding="utf-8-sig",newline="") as f:
        observations=list(csv.DictReader(f))
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE rainfall (day text PRIMARY KEY, tenths integer NOT NULL)")
        for r in observations:
            whole,frac=r["PRCP"].split(".")
            assert len(frac)==1 and int(whole)>=0
            db.execute("INSERT INTO rainfall VALUES (?,?)",(r["DATE"],int(whole)*10+int(frac)))
        months=db.execute("""SELECT substr(day,1,7),count(*),sum(tenths>=10),
                                  sum(tenths),max(tenths)
                             FROM rainfall GROUP BY substr(day,1,7) ORDER BY 1""").fetchall()
        plan=json.loads((here/"pilot.json").read_text(encoding="utf-8"))
        for month,days,wet,total,peak in months:
            peak_date,=db.execute("SELECT min(day) FROM rainfall WHERE day LIKE ? AND tenths=?",
                                  (month+"%",peak)).fetchone()
            expected=[month,str(days),str(wet),f"{total//10}.{total%10}",peak_date,
                      f"{peak//10}.{peak%10}"]
            early=plan["cases"][month+"-oldest"]
            late=plan["cases"][month+"-newest"]
            assert early["input"].splitlines()[1:] == late["input"].splitlines()[:0:-1]
            assert early["expected"][1] == late["expected"][1] == expected
            print(*expected)


if __name__ == "__main__":
    verify()
