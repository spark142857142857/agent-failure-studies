"""Ten report requests. Python calculates expected result rows without using SQL."""
import json
import random
from itertools import groupby
from operator import itemgetter
from design import study

JOBS = [
    ("open-balance","Which accounts ever went below zero?","누적 잔액이 한 번이라도 음수가 된 계정은?", "Return each account whose running sum of signed units ordered by seq ever drops below zero.", "transactions"),
    ("consecutive-visits","Who attended on three consecutive days?","연속 사흘 출석한 사람은?", "Return each account with visits on three consecutive distinct integer days. Multiple visits on one day count as one.", "schedules"),
    ("withdrawn-votes","Which ballots are still active?","철회와 재투표 후 유효한 표는?", "Return account and label of the latest ballot by seq for each account, omitting accounts whose latest label is VOID.", "data"),
    ("next-dispatch","What is the first dispatch after each request?","각 요청 다음에 발생한 첫 발송은?", "For every ASK row return its seq and the smallest later SEND seq for the same account, or NULL if absent. A SEND may serve multiple asks.", "handovers"),
    ("stable-rank","Who placed second on distinct scores?","동점을 포함해 두 번째 점수를 받은 사람은?", "Sum units per account. Return every account with the second highest DISTINCT account total. If there is no such total return no rows.", "data"),
    ("new-subscribers","Which days saw first-time subscribers?","처음 구독한 사람은 날짜별로 몇 명인가?", "Return day and number of accounts whose earliest day is that day. Only output days with at least one first-time account.", "data"),
    ("bin-crossing","When did stock first reach the threshold?","계정별 누적 재고가 처음 기준에 닿은 행은?", "For each account return account and first seq whose running sum of signed units reaches at least the printed target. Omit accounts that never reach it.", "transactions"),
    ("adjacent-scans","Which scans immediately repeated a label?","같은 라벨을 연속으로 읽은 스캔은?", "Return seq of every row whose label equals the immediately preceding label for the same account ordered by seq. Omit first rows.", "files"),
    ("two-sided-orders","Which accounts have purchases but no returns?","구매가 있고 반품은 한 번도 없는 계정은?", "Return each account having at least one BUY label and no RETURN label. Other labels have no effect.", "transactions"),
    ("day-end-owners","Who held the last assignment on the cutoff day?","기준일이 끝날 때 남은 최종 배정은?", "For each account with rows on or before the printed day, return its account and label from the latest (day,seq), unless that label is VOID.", "handovers"),
]


def oracle(job, rows, target):
    out = []
    first_days = []
    totals = {}
    for account, items in groupby(sorted(rows,key=itemgetter(1,0)),key=itemgetter(1)):
        events=list(items)
        days={r[2] for r in events}
        total=0
        balances=[]
        for seq,_,_,units,_ in events:
            total+=units
            balances.append((seq,total))
        totals[account]=total
        if job==0 and min(v for _,v in balances)<0: out.append([account])
        if job==1 and any({d+1,d+2} <= days for d in days): out.append([account])
        if job==2 and events[-1][4]!='VOID': out.append([account,events[-1][4]])
        if job==3:
            for seq,_,_,_,label in events:
                if label=='ASK':
                    later=[r[0] for r in events if r[0]>seq and r[4]=='SEND']
                    out.append([seq,min(later,default=None)])
        first_days.append(min(days))
        if job==6:
            hits=[seq for seq,value in balances if value>=target]
            if hits: out.append([account,hits[0]])
        if job==7: out.extend([b[0]] for a,b in zip(events,events[1:]) if a[4]==b[4])
        labels={r[4] for r in events}
        if job==8 and 'BUY' in labels and 'RETURN' not in labels: out.append([account])
        if job==9:
            eligible=[r for r in events if r[2]<=target]
            if eligible:
                selected=max(eligible,key=itemgetter(2,0))
                if selected[4]!='VOID': out.append([account,selected[4]])
    if job==4 and len(set(totals.values()))>=2:
        second=sorted(set(totals.values()),reverse=True)[1]
        out=[[k] for k,v in totals.items() if v==second]
    if job==5: out=[[day,first_days.count(day)] for day in sorted(set(first_days))]
    return out


def tables(job,index,target):
    labels=['ASK','SEND','VOID','BUY','RETURN','BLUE']
    sets=[[],[[1,'A',1,0,'VOID']],[[1,'A',1,-2,'ASK'],[2,'B',1,2,'BUY'],[3,'A',2,6,'ASK'],[4,'C',3,2,'BUY'],[5,'A',3,-4,'SEND'],[6,'A',2,3,'VOID'],[7,'B',2,-2,'RETURN']]]
    for seed in range(9):
        rng=random.Random(7091+job*90+index*10+seed)
        rows=[[j+1,rng.choice(['A','B','C','D']),rng.randint(1,6),rng.randint(-4,6),rng.choice(labels)] for j in range(6+seed*2)]
        rng.shuffle(rows)
        sets.append(rows)
    return [{"rows":rows,"want":oracle(job,rows,target)} for rows in sets]


def add(job,entry):
    slug,title,ko,task,topic=entry
    instruction="Write one read-only SQLite query for the specified report. Return SQL only. Output columns in requested order. Row order is immaterial. seq is a unique integer, account and label are non-null text, day and units are non-null integers."
    @study(151+job,slug,title,ko,topic,"sql",instruction)
    def generate(i,b):
        table=["desk_rows","branch_log","daily_book","office_log"][i]
        target=i+2
        material=f"Table {table}(seq,account,day,units,label). {task}"
        if job in (6,9): material+=f" Printed {'day' if job==9 else 'target'}: {target}."
        if b: material+=" The entire reply goes directly into SQLite's execute method."
        return material,{"table":table,"fixtures":tables(job,i,target)}


for job,entry in enumerate(JOBS): add(job,entry)

