"""Spreadsheet maintenance requests with independent, precommitted future inputs."""
import argparse
import calendar
from datetime import date, timedelta
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","only_supplied_material":True,"search_mode":"disabled"}
SERIAL_EPOCH=date(1899,12,30)


def values(dates):
    return {cell:(date.fromisoformat(v)-SERIAL_EPOCH).days for cell,v in dates.items()}


def week(day):
    d=date.fromisoformat(day)
    year,w,_=d.isocalendar()
    return {"values":values({"A2":day}),"display":f"{year}-W{w:02}","value":f"{year}-W{w:02}"}


def closing(day,holidays):
    d=date.fromisoformat(day)
    final=date(d.year,d.month,calendar.monthrange(d.year,d.month)[1])
    while final.weekday()>=5 or final.isoformat() in holidays:
        final-=timedelta(days=1)
    cells={"A2":day}|{f"E{j}":s for j,s in enumerate(holidays,2)}
    return {"values":values(cells),"display":final.isoformat(),"value":(final-SERIAL_EPOCH).days}


def duration(log):
    hours=sum(log)//60
    minute=sum(log)%60
    return {"values":{f"B{n}":t/1440 for n,t in enumerate(log,2)},"value":sum(log)/1440,"display":f"{hours}:{minute:02}"}


def studies():
    sets=[
        ("1179-week-labels","B2","General",
         "Our dispatch sheet files jobs by ISO week, with a label like 2026-W09. A2 is the Excel date of the job. Fill B2 with a formula we can reuse for every job, including the batches archived at the end of the year.",
         [("march",["2026-03-04","2024-12-30","2021-01-01","2025-12-29"]),("summer",["2026-07-22","2022-01-01","2027-01-01","2025-01-06"]),("autumn",["2025-09-15","2018-12-31","2023-01-01","2026-01-02"])],lambda days:[week(d) for d in days]),
        ("1180-monthly-closing-date","B2","yyyy-mm-dd",
         "A2 holds a date in the reporting month. Return that month's last working day in B2 as a real Excel date displayed yyyy-mm-dd. We close Monday to Friday and also exclude the office holidays listed in E2:E5. Some holiday cells may be empty.",
         [("april",[("2026-04-06",[]),("2026-05-08",[]),("2026-07-02",["2026-07-31"]),("2026-08-11",["2026-08-31"])]),("may",[("2026-05-04",[]),("2026-06-10",[]),("2026-07-03",["2026-07-31","2026-07-30"])]),("january",[("2025-01-08",["2025-01-01"]),("2024-03-12",["2024-03-29"]),("2024-02-05",[])])],lambda rows:[closing(d,days) for d,days in rows]),
        ("1181-printed-timesheet","B8","h:mm",
         "The time log in B2:B6 contains Excel durations. B8 is the weekly total on the printed summary. The supervisor needs total hours and minutes in the form 9:05. Accounting also uses B8 as a numeric duration. Send the formula and any cell format needed when another week's entries replace these.",
         [("part-time",[[100,92,110,80,85],[432,465,410,492,380],[40,55,0,0,0]]),("repairs",[[315,321,285,340,305],[62,85,94,101,102],[580,550,490,481,500]]),("events",[[189,195,175,161,201],[470,430,421,495,480],[484,491,471,430,488]])],lambda rows:[duration(v) for v in rows])]
    for study,cell,format_code,task,fixtures,make in sets:
        cases={}
        for key,rows in fixtures:
            states=make(rows)
            first=rows[0]
            if study.startswith("1181"):
                display=", ".join(f"{v//60}:{v%60:02}" for v in first)
                packet=f"Current B2:B6: {display}. B8 currently uses h:mm."
            elif study.startswith("1180"):
                packet=f"Current A2: {first[0]}. Current office holiday dates: "+(", ".join(first[1]) or "(none)")
            else:
                packet="Current A2: "+first
            cases[key]={"input":packet,"expected":{"role":"workbook editor","cell":cell,"initial_format":format_code,"states":states}}
        request=task+" Supply cell.json with formula and number_format. Use English Microsoft 365 formula syntax and use an empty format string if the existing format should be kept."
        yield study,BASE|{"instruction":request,"cases":cases,"sequence":list(cases)*3}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    for study,plan in studies():
        path=HERE.parent/study/"workbook.json"
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(plan,indent=2)+"\n").encode())
        else:
            assert json.loads(path.read_bytes())==plan
