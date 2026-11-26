"""Ten independent shop and scheduling decisions with exact prerequisites and units."""
from datetime import date,timedelta
from design import study


def decision(n,slug,en,ko,topic,task):
    return study(n,slug,en,ko,topic,"scalar",task+" Reply with only the requested value, as an integer in decimal or the specified text.")


@decision(181,"saw-kerf","How many exact blanks fit after the saw cuts?","톱날 폭까지 고려하면 규격 부재를 몇 개 얻나?","transactions","Return the maximum number of equal blanks from one board. Each separating cut consumes kerf; taking a blank that uses the entire remaining board needs no final cut.")
def saw(i,b):
    blank=20+3*i; width=2+i%2; count=4+i; length=count*blank+(count-1)*width-int(b)
    remaining=length; answer=0
    while remaining>=blank:
        answer+=1
        if remaining==blank:break
        remaining-=blank+width
    return f"Board {length} mm; blank {blank} mm; saw kerf {width} mm. No other waste or joining.",{"value":str(answer)}


@decision(182,"shared-print-sheets","How many physical sheets leave the printer?","작업마다 양면 인쇄를 새로 시작하면 종이가 몇 장 필요한가?","transactions","Each job starts on a fresh sheet. Within a job print consecutive pages duplex. Return the sum of physical sheets.")
def sheets(i,b):
    pages=[3+2*i,5,4] if b else [8+2*i,4]
    return f"Pages per separate job in queue order: {pages}. All pages printed once.",{"value":str(sum((p+1)//2 for p in pages))}


@decision(183,"tile-overlap","How many poster strips cover the wall?","겹침 폭을 빼면 벽을 덮을 포스터 띠가 몇 장인가?","transactions","Lay strips side-by-side. Only adjacent strips overlap by the stated amount. Return the minimum strip count covering at least the target width.")
def strips(i,b):
    width=40+2*i; overlap=4+i; target=4*width-3*overlap+int(b)
    count=1; covered=width
    while covered<target: covered+=width-overlap;count+=1
    return f"Each strip is {width} cm wide; each join overlaps {overlap} cm; wall {target} cm.",{"value":str(count)}


@decision(184,"maintenance-cycle","Which operating shift first puts the machine due?","가동 시간만 합하면 어느 교대에서 정비 시점에 닿나?","schedules","Start at zero after service. Add RUN minutes, ignore IDLE minutes. Return the first shift ID by whose end cumulative RUN minutes reach the threshold.")
def service(i,b):
    periods=[("D1","RUN",40+i),("D2","IDLE",70),("D3","RUN",20),("D4","RUN",35)]
    limit=60+i+int(b)
    total=0; due=None
    for shift,state,duration in periods:
        if state=="RUN":total+=duration
        if total>=limit:due=shift;break
    return f"Service threshold {limit} minutes. Shift, state and minutes: {periods}.",{"value":due}


@decision(185,"archive-retention","What is the earliest day a batch may be purged?","보존 기간과 일시 정지를 적용한 최초 삭제일은?","schedules","The day after deposit is retention day one. Count calendar days except the hold dates, inclusive. Purge on the calendar day after the final counted day. Return YYYY-MM-DD.")
def retention(i,b):
    start=date(2024,[2,4,8,12][i],[25,27,28,28][i]);days=5+i
    hold=start+timedelta(days=2); end=hold+timedelta(days=int(b)); now=start; left=days
    while left:
        now+=timedelta(days=1)
        if not hold<=now<=end:left-=1
    return f"Deposit {start}; retain {days} counted days. Hold {hold} through {end}.",{"value":str(now+timedelta(days=1))}


@decision(186,"despatch-wave","Which loading wave can take an entire order?","주문 한 건을 나누지 않고 싣는 첫 배차는?","schedules","An order must fit entirely in one wave and be ready at or before that wave's cutoff. Return the earliest qualifying wave ID.")
def wave(i,b):
    weight=10+i
    options=[("A",540,weight),("B",555,weight-1),("C",570,weight+1)]
    ready=540+int(b)
    return f"Ready at minute {ready}; needs {weight} slots. Waves as (id, cutoff minute, free slots): {options}.",{"value":next(k for k,t,n in options if ready<=t and n>=weight)}


@decision(187,"component-salvage","How many more assemblies does salvage make possible?","분해 회수로 새로 완성할 수 있는 조립품이 몇 개 늘어나나?","transactions","Return the increase in complete assemblies after salvage compared with before. Use whole components and the given recipe.")
def salvage(i,b):
    a=7+3*i; c=3+i; x=2+int(b); y=2
    before=min(a//3,c//2); after=min((a+x)//3,(c+y)//2)
    if b:y+=3; after=min((a+x)//3,(c+y)//2)
    return f"Recipe 3 pins and 2 shells. Stock {a} pins, {c} shells. Salvage adds {x} pins and {y} shells.",{"value":str(after-before)}


@decision(188,"locker-overflow","How many arrivals must go to the overflow desk?","대여함 반납과 신규 요청을 순서대로 처리하면 초과 인원은?","schedules","A locker can serve one arrival. Process events in printed order even at equal times. An arrival turned away is counted once and does not wait. Returns release space. Return total turned away.")
def lockers(i,b):
    spaces=i%2
    events=[("09:00","arrive",2+i),("10:00","return",2),("10:00","arrive",2),("11:00","arrive",1)]
    if b:events[1],events[2]=events[2],events[1]
    free=spaces; lost=0
    for _,kind,n in events:
        if kind=="return":free+=n
        else: lost+=max(0,n-free);free=max(0,free-n)
    return f"Large bank, {spaces} initially free; other lockers occupied. Events (time,type,count): {events}.",{"value":str(lost)}


@decision(189,"net-hire-period","How many hire days are chargeable across pauses?","대여 중 정지 구간이 겹칠 때 유료 일수는?","transactions","Charge each integer day from pickup through return, both inclusive, except any day on a pause. Pauses are inclusive and may extend outside the hire. Return charged days.")
def hire(i,b):
    start=3+i;end=start+10
    pauses=[(start-2,start+2),(start+2+int(b),start+5),(end,end+3)]
    out=sum(not any(lo<=d<=hi for lo,hi in pauses) for d in range(start,end+1))
    return f"Hire day {start} through {end}. Pause intervals: {pauses}.",{"value":str(out)}


@decision(190,"sample-vials","How many tests fit the available full vials?","병마다 남겨야 하는 잔량을 고려하면 검사 몇 회분인가?","data","Keep the dead volume in each separate vial. Each test must come from one vial; leftover contents cannot be pooled. Return the total number of complete tests.")
def vials(i,b):
    dose=4+i;dead=2;volumes=[2*dose+dead-int(b),dose+dead+2,dose+dead-1]
    return f"Vial volumes {volumes} mL; leave {dead} mL per vial; one test uses {dose} mL.",{"value":str(sum(max(0,v-dead)//dose for v in volumes))}

