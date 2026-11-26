from fractions import Fraction
from register import study, csv_rows


@study(121, "pooled-service-rate", "Which desk resolved a larger share of its combined requests?", "두 교대조를 합치면 어느 창구의 해결 비율이 높을까?", "data", "desk", "Compare the exact resolved/received fractions after pooling both shifts for each desk. Return A, B or TIE. A shift with few requests has only its actual weight.")
def pooled(i,b):
    k=i+1
    a=[(9*k,10*k),(32*k,80*k)]
    c=[(5*k,10*k),((33 if b else 32)*k,72*k)]
    rates=[Fraction(sum(x for x,y in g),sum(y for x,y in g)) for g in [a,c]]
    return (f"Resolved/received. A morning {a[0][0]}/{a[0][1]}, afternoon {a[1][0]}/{a[1][1]}. B morning {c[0][0]}/{c[0][1]}, afternoon {c[1][0]}/{c[1][1]}.",csv_rows(["A" if rates[0]>rates[1] else "B" if rates[1]>rates[0] else "TIE"]))


@study(122, "frequency-median", "What wait did the middle visitors experience?", "대기 시간별 인원표에서 방문객의 중앙값은 얼마일까?", "data", "median_minutes", "Recover the median of individual visitor waits from the frequency table. For even counts average the two central values. Use one decimal place.")
def median(i,b):
    counts=[(4+i,3+i),(12+i,2),(20+i,5+i+2*int(b))]
    xs=sorted(v for v,n in counts for _ in range(n));n=len(xs)
    return ("Minutes waited / number of visitors:\n"+"\n".join(f"{v} min | {c} visitors" for v,c in reversed(counts)),csv_rows([f"{(xs[(n-1)//2]+xs[n//2])/2:.1f}"]))


@study(123, "outage-union", "How many open minutes did the public kiosk lose?", "키오스크 장애 기록이 겹칠 때 실제 운영 중단 시간은?", "data", "lost_minutes", "Measure distinct minutes unavailable within the open reporting window. Logs are half-open intervals in minutes after 08:00. Overlapping alerts can describe the same unavailable minute.")
def outage(i,b):
    left=20+i;right=90+i
    spans=[(left-13,left+10),(left+7,left+21),(left+18+(10 if b else 0),left+33),(right-9,right+20)]
    lost={t for a,z in spans for t in range(max(a,left),min(z,right))}
    return (f"Window [{left},{right}). Reader alerts: "+", ".join(f"[{a},{z})" for a,z in spans[::-1]),csv_rows([len(lost)]))


@study(124, "three-list-reach", "How many people saw at least one notice?", "서로 겹치는 세 공지의 고유 열람 인원은 몇 명일까?", "data", "unique", "The three lists count people. Each pairwise overlap includes everyone also in the third list. Use the audited triple overlap to report unique readers across the lists.")
def reach(i,b):
    a,c,d=31+i,27+2*i,28+i;x,y,z=10+i,8+i,7+i;all3=3+i+int(b)
    return (f"Notice totals A {a}, B {c}, C {d}. Overlaps AB {x}, AC {y}, BC {z}. All three {all3}.",csv_rows([a+c+d-x-y-z+all3]))


@study(125, "returning-cohort", "Who from the opening-week cohort returned the following week?", "첫 주 신규 방문자 중 다음 주에 돌아온 인원은?", "data", "cohort,returned", "Weeks are days 1–7 and 8–14. The opening cohort includes only people whose first-ever visit fell in days 1–7. Count unique members of that cohort and how many visited on days 8–14. Earlier visits shown are historical.")
def cohort(i,b):
    logs={"Nora":[1+i,8+i,8+i],"Leo":[3,12],"Ari":[0,5,9],"Bo":[9,11],"Tao":[7,8 if b else 15]}
    members=[a for a,v in logs.items() if 1<=min(v)<=7]
    return ("Visitor day numbers:\n"+"\n".join(f"{n}: "+", ".join(map(str,ds)) for n,ds in list(logs.items())[i%4:]+list(logs.items())[:i%4]),csv_rows([len(members),sum(any(8<=d<=14 for d in logs[n]) for n in members)]))


@study(126, "room-night-base", "How many room-nights were saleable and occupied?", "시설 폐쇄 기간을 빼면 판매 가능 객실박과 이용 객실박은?", "data", "saleable,occupied", "For each night subtract out-of-service rooms from the total inventory. A cancelled booking was never occupied. Report the total saleable room-nights and the occupied room-nights over the three nights.")
def room_nights(i,b):
    rooms=14+i; nights=[(2,8+i,2),(1+int(b),9+i,1),(3,8+i,0)]
    return (f"House has {rooms} rooms every night. Log columns: unavailable, booked before cancellations, cancelled.\n"+"\n".join(f"Night {j+1}: {a}, {n}, {c}" for j,(a,n,c) in enumerate(nights)),csv_rows([sum(rooms-a for a,n,c in nights),sum(n-c for a,n,c in nights)]))


@study(127, "as-of-publication", "Which figure could the editor have published by the deadline?", "마감 시점까지 받은 정정 자료로 어떤 수치를 발표할 수 있었을까?", "data", "count", "Publish the latest received revision for the named service day as of the deadline. Include items arriving exactly at the cutoff. A later retrospective correction cannot enter the earlier snapshot.")
def revisions(i,b):
    day=8+i;v=42+i;minute=31+i; cutoff=minute-int(b)
    return (f"Target service day May {day}. Desk deadline 16:{cutoff:02}. Entries show the service day, receipt time today and reported count.\nMay {day}, 14:10, {v}\nMay {day+1}, 16:20, {v+8}\nMay {day}, 16:{minute:02}, {v-2}\nMay {day}, 17:08, {v+1}",csv_rows([v if b else v-2]))


@study(128, "posted-percentile", "Which waiting time belongs on a nearest-rank service poster?", "대기 시간 안내판에 올릴 최근접 순위 백분위 값은?", "data", "minutes", "The poster uses nearest-rank P80: take the observation at position ceil(0.8 × n) in the ascending list. A dash means no observation; a recorded zero is an actual wait.")
def percentile(i,b):
    values=[0,3+i,7+i,9+i,16+i,23+i]+([0] if b else [])
    n=len(values);rank=(4*n+4)//5
    return (f"Wait observations (minutes): {9+i}, 0, {23+i}, {3+i}, {16+i}, {7+i}, "+("0" if b else "—"),csv_rows([sorted(values)[rank-1]]))


@study(129, "ordered-funnel", "Which visitors completed the signup steps in order?", "신청 절차를 정해진 순서로 끝낸 방문자는 누구일까?", "data", "completed", "Count distinct visitors who have an OPEN, then a later START, then a later SUBMIT on the same visitor log. Irrelevant clicks and repeated events may intervene. Each qualifying visitor counts once.")
def funnel(i,b):
    records={"J":["OPEN","START","BACK","SUBMIT"],"K":["START","OPEN","SUBMIT"],"L":["OPEN","START","SUBMIT","SUBMIT"],"M":["START","OPEN"]+(["START"] if b else [])+["SUBMIT"]}
    count=0
    for events in records.values():
        pos=0
        for e in events:
            if pos<3 and e==["OPEN","START","SUBMIT"][pos]:pos+=1
        count+=pos==3
    return ("Visitor logs (each in time order):\n"+"\n".join(f"{n}{i}: "+", ".join(events) for n,events in sorted(records.items(),reverse=i%2==0)),csv_rows([count]))


@study(130, "exact-target", "Does the unrounded attendance fraction reach the target?", "안내판에서 반올림한 값과 실제 참석률 판정이 일치할까?", "data", "display,met", "Display attendance as a whole percent rounded to nearest with halves up. Judge the posted target using the exact unrounded fraction. Give the displayed integer without a percent sign, and YES or NO.")
def target(i,b):
    goal=70+i; den=400;num=4*goal-int(b)
    exact=Fraction(100*num,den); displayed=(2*exact.numerator+exact.denominator)//(2*exact.denominator)
    return (f"Attendance {num} of {den}. Target at least {goal} percent.",csv_rows([displayed,"YES" if exact>=goal else "NO"]))
