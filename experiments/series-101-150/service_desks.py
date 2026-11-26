from register import study, csv_rows
from datetime import date, timedelta


def clock(minutes):
    return f"{minutes // 60 % 24:02}:{minutes % 60:02}"


@study(101, "platform-connection", "Which onward train can the group actually board?", "승강장 이동 후 어느 열차에 탈 수 있을까?", "schedules", "train", "Doors close two minutes before departure. The group can board if it reaches the platform at or before closing. Give the earliest boardable train ID.")
def train(i, b):
    arrival = 481 + i * 17
    walks = [4+i, 9-i, 6+i]
    dep = [arrival+walks[0]+2, arrival+walks[1]+7, arrival+walks[2]+15]
    records = [(f"T{j+1}", dep[j], walks[j]) for j in range(3)]
    arrival += int(b)
    chosen = min((d, n) for n,d,w in records if arrival+w <= d-2)[1]
    return (f"Arrival at interchange {clock(arrival)}. The onward notice lists train, departure, walk from arrival platform in minutes.\n"+
            "\n".join(f"{n} | {clock(d)} | {w}" for n,d,w in reversed(records)), csv_rows([chosen]))


@study(102, "booking-room-count", "How many rooms must the organiser open?", "준비 시간을 포함하면 강의실이 몇 개 필요할까?", "schedules", "rooms", "All classes need one interchangeable room. A room stays occupied for the stated reset period after each class. At the exact release time another class may start. Give minimum simultaneous rooms.")
def rooms(i,b):
    t=540+i*13; reset=3+i
    spans=[(t,t+20),(t+7,t+26),(t+20+reset-int(b),t+42),(t+45,t+53)]
    events=sorted([(a,1) for a,z in spans]+[(z+reset,-1) for a,z in spans])
    active=peak=0
    for _,v in events:
        active+=v
        peak=max(peak,active)
    return (f"Room reset: {reset} minutes. Today's classes:\n"+"\n".join(f"{clock(a)} to {clock(z)}" for a,z in spans[::-1]),csv_rows([peak]))


@study(103, "laundry-dryer", "When can a second laundry load be collected?", "공용 건조기를 쓰는 두 번째 세탁물은 언제 찾을 수 있을까?", "schedules", "pickup", "Two washers run independently. A single dryer serves loads in order of wash completion. A transfer occupies the dryer for the stated transfer time before each drying cycle. Report the second named load's finish as HH:MM.")
def laundry(i,b):
    start=460+19*i; wash_a=18+i; dry_a=24+i; wash_b=wash_a+dry_a+5+(8 if b else -8); transfer=3
    finish=max(start+wash_b,start+wash_a+transfer+dry_a)+transfer+15+i
    return (f"Both washers start at {clock(start)}. Blue wash {wash_a} min, dry {dry_a} min. Green wash {wash_b} min, dry {15+i} min. Transfer time {transfer} min. Pickup is for Green.",csv_rows([clock(finish)]))


@study(104, "hold-open-days", "Which date is the last collection day for a library hold?", "도서관 예약 도서의 마지막 수령일은 언제일까?", "schedules", "last_date", "Count only open days strictly after the notification date. The hold expires at closing on the Nth such day. Sundays and listed closures are closed. Use YYYY-MM-DD.")
def holds(i,b):
    start=date(2026,11,26)+timedelta(days=4*i)
    n=2+i%3; holiday=start+timedelta(days=1)
    while holiday.weekday()==6:holiday+=timedelta(days=1)
    closed=holiday if b else holiday+timedelta(days=12)
    d=start; remain=n
    while remain:
        d+=timedelta(days=1)
        if d.weekday()!=6 and d!=closed:remain-=1
    return (f"Notice sent {start.isoformat()} ({start:%A}). Open Monday through Saturday. Additional closure {closed}. Hold lasts {n} open days.",csv_rows([d.isoformat()]))


@study(105, "equipment-pair", "Which room has both resources free for the whole recording?", "녹음 내내 두 장비를 모두 쓸 수 있는 방은 어디일까?", "schedules", "room", "Choose the alphabetically first room with both a microphone and a camera available for the entire session. Bookings use start-inclusive end-exclusive times. Return NONE if neither qualifies.")
def equipment(i,b):
    t=600+11*i; end=t+24+i
    bookings=[("A","mic",t-18,t+int(b)),("A","camera",end,end+15),("B","mic",t-25,t-1),("B","camera",end-(i%2),end+9)]
    rooms=[r for r in "AB" if not any(n==r and a<end and e>t for n,_,a,e in bookings)]
    return (f"Session {clock(t)}–{clock(end)}. Occupied resources:\n"+"\n".join(f"{n} {part}: {clock(a)}–{clock(e)}" for n,part,a,e in bookings[::-1]),csv_rows([next(iter(rooms),"NONE")]))


@study(106, "overnight-window", "Is the loading bay open when the driver arrives after midnight?", "자정 후 도착한 차량이 하역장을 이용할 수 있을까?", "schedules", "status", "An overnight bay window belongs to the weekday on which it starts. End times are exclusive. Other nights are closed. Give OPEN or CLOSED at arrival.")
def overnight(i,b):
    weekdays=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    e=44+i*9
    return (f"Only {weekdays[i]} nights: 22:15 through {clock(e)} the next morning. Arrival {weekdays[i+1]} at {clock(e-1+int(b))}.",csv_rows(["CLOSED" if b else "OPEN"]))


@study(107, "usher-breaks", "Does the usher's longest continuous duty exceed the desk limit?", "안내원의 최장 연속 근무가 내부 기준을 넘을까?", "schedules", "longest,relief", "A break of at least the posted minimum resets the duty clock. Shorter gaps count as continuous duty time. From first duty start to final duty end, report the longest continuous span in minutes and YES if it strictly exceeds the local limit.")
def breaks(i,b):
    t=540+i*7; m=12+i
    spans=[(t,t+26),(t+31,t+57),(t+57+m-int(b),t+91+m-int(b))]
    groups=[]; first,last=spans[0]
    for a,z in spans[1:]:
        if a-last>=m:groups.append(last-first);first=a
        last=z
    longest=max(groups+[last-first])
    return (f"Local desk limit 65 minutes, qualifying break {m} minutes. Duties: "+", ".join(f"{clock(x)}–{clock(y)}" for x,y in spans),csv_rows([longest,"YES" if longest>65 else "NO"]))


@study(108, "day-pass", "Is the museum pass valid at the second entrance?", "박물관 재입장 시 이용권이 유효할까?", "schedules", "admit", "Apply the branch's printed expiry policy. A duration pass expires exactly at its endpoint; a calendar pass expires at local midnight. Same local time zone throughout. Give YES or NO.")
def passes(i,b):
    day=date(2026,10,28)+timedelta(days=i)
    t=920+i*9
    return (f"Activated {day} {clock(t)}. Second entrance {day+timedelta(days=1)} {clock(t-5)}. Printed validity: "+("activation calendar day only." if b else "24 hours from activation."),csv_rows(["NO" if b else "YES"]))


@study(109, "reverse-dispatch", "When must the print shop start to meet a pickup cutoff?", "정해진 수거 시각을 맞추려면 언제 인쇄를 시작해야 할까?", "schedules", "start", "After printing, binding and inspection can run in parallel on proof copies. Packing starts after both finish and must finish by pickup. Give the latest print start as HH:MM.")
def dispatch(i,b):
    t=850+9*i; printtime=19+i; bind=13+i; audit=bind+(7 if b else -6); pack=6+i%3
    return (f"Pickup {clock(t)}. Print {printtime} minutes. Bind {bind} minutes. Inspect {audit} minutes. Pack {pack} minutes. No waiting between available stages.",csv_rows([clock(t-printtime-max(bind,audit)-pack)]))


@study(110, "shuttle-parties", "Which whole parties board a shuttle under the queue rule?", "일행을 나누지 않는 셔틀에는 어디까지 탈 수 있을까?", "schedules", "party,board", "Parties board in order and cannot split. At the first party that does not fit, stop boarding; all later parties wait. Report YES or NO for every party.")
def shuttle(i,b):
    sizes=[2+i%2,4+i%3,1,2]
    cap=sum(sizes[:2])-int(b)
    remain=cap; blocked=False; result=[]
    for name,size in zip("JKLM",sizes):
        if size>remain:blocked=True
        if not blocked:remain-=size
        result.append([name,"NO" if blocked else "YES"])
    return (f"Available seats {cap}. Parties at the gate from first to last: "+", ".join(f"{n} ({s})" for n,s in zip("JKLM",sizes)),csv_rows(*result))
