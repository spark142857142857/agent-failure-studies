from math import pi
from register import study, csv_rows
from draw_cards import image_for, board, hand, shortest


@study(141, "clock-photo", "What time does the wall clock on the pickup slip show?", "수령표의 아날로그 시계는 몇 시 몇 분일까?", "schedules", "time", "Read the pictured analog clock. Use two-digit 12-hour HH:MM. The longer hand gives minutes.")
def face(i,b):
    h=[2,5,8,11,3,9][i];m=[55,5,27,58,32,43][i]+int(b)
    def draw(p,t):
        board(t,"Pickup desk","Wall clock at the time of collection")
        cx,cy,r=423,298,178
        p.ellipse((cx-r,cy-r,cx+r,cy+r),outline="#334753",width=4,fill="white")
        for j in range(60):
            angle=j*pi/30
            p.line([hand(cx,cy,r-2,angle),hand(cx,cy,r-(12 if j%5==0 else 6),angle)],fill="#435562",width=2)
            if j%5==0:t(*hand(cx,cy,r-29,angle),str(j//5 or 12),21,anchor="mm")
        p.line([(cx,cy),hand(cx,cy,90,(h+m/60)*pi/6)],fill="#172631",width=9)
        p.line([(cx,cy),hand(cx,cy,135,m*pi/30)],fill="#244966",width=5)
        p.ellipse((cx-6,cy-6,cx+6,cy+6),fill="#172631")
    return "Read the clock face on this slip.",csv_rows([f"{h:02}:{m:02}"]),image_for("141-clock-photo",i,b,draw)


@study(142, "offset-ruler", "How long is the sample when its edge is away from ruler zero?", "눈금자의 영점과 떨어진 견본 길이는 얼마일까?", "data", "millimetres", "Read the sample's two guide lines against the millimetre ticks and report its length in whole millimetres. Numbered labels are centimetres.")
def ruler(i,b):
    left=[8,13,19,22,25,31][i];length=[34,29,42,35,23,37][i]+int(b)
    def draw(p,t):
        board(t,"Frame shop","Measure the horizontal sample between its guide lines.")
        x=lambda v:55+v*9
        p.rectangle((x(left),190,x(left+length),255),fill="#9e572b",outline="black")
        for n in [left,left+length]:p.line((x(n),255,x(n),329),width=2,fill="#852e23")
        p.line((x(0),330,x(80),330),width=3,fill="black")
        for n in range(81):
            size=39 if n%10==0 else 23 if n%5==0 else 14
            p.line((x(n),330,x(n),330+size),width=2,fill="black")
            if n%10==0:t(x(n),390,n//10,23,anchor="mm")
        t(790,389,"cm",18)
    return "Read the ruler in the attached workshop photograph-style diagram.",csv_rows([length]),image_for("142-offset-ruler",i,b,draw)


@study(143, "shelf-diagram", "Which shelf bin contains the requested SKU rather than its look-alike?", "비슷한 품번이 있는 진열표에서 정확한 보관함을 찾을 수 있을까?", "handovers", "bin", "Match the entire SKU on the shelf card exactly. Return its bin as row letter followed by column number, using the labels on the diagram.")
def shelves(i,b):
    target=["P0-82","LT-17","K4-60","SR-09","M1-76","TX-48"][i]
    look=["PO-82","LT-71","K4-06","SR-90","MI-76","TX-84"][i]
    labels=[f"D{i}{n}-5" for n in range(12)]
    a=(2*i+1)%12;c=(a+5)%12
    labels[a],labels[c]=(look,target) if b else (target,look)
    rows=list("CBA" if i>=3 else "ABC");cols=list("4321" if i%2 else "1234")
    def draw(p,t):
        board(t,"Parts shelf","Use the printed row and column identifiers.")
        for x,col in enumerate(cols):t(195+170*x,146,col,27,anchor="mm")
        for y,row in enumerate(rows):
            t(67,218+95*y,row,27,anchor="mm")
            for x in range(4):
                x0,y0=113+170*x,175+95*y
                p.rectangle((x0,y0,x0+160,y0+82),outline="#466779",fill="white",width=2)
                t(x0+80,y0+41,labels[4*y+x],25,anchor="mm")
    index=labels.index(target)
    return "Pick SKU "+target+".",csv_rows([rows[index//4]+cols[index%4]]),image_for("143-shelf-diagram",i,b,draw)


@study(144, "audio-peak-hold", "Which channel registered the higher peak during a sound check?", "현재 음량과 별개로 사운드체크에서 피크가 더 높았던 채널은?", "data", "channel", "Read the saved peak markers on the two level meters. The solid bar is the current level. Give LEFT, RIGHT or TIE for the higher recorded peak.")
def levels(i,b):
    peaks=[10+i%3,10+i%3+(1 if b else -(i%2))]
    def draw(p,t):
        board(t,"Sound check","Solid bar = current level     Orange diamond = peak held")
        for row,(name,current,peak) in enumerate(zip(["LEFT","RIGHT"],[8,4+i%3],peaks)):
            y=224+row*115;t(40,y,name,25,anchor="lm")
            for n in range(15):
                x=183+n*39;p.rectangle((x,y-16,x+32,y+16),fill="#287676" if n<current else "#e0e7e7")
            x=198+(peak-1)*39
            p.polygon([(x,y-44),(x+9,y-34),(x,y-24),(x-9,y-34)],fill="#a9440a")
        t(180,432,"quieter",20);t(690,432,"louder",20)
    winner="TIE" if peaks[0]==peaks[1] else "LEFT" if peaks[0]>peaks[1] else "RIGHT"
    return "Compare the held peaks in the attached meter image.",csv_rows([winner]),image_for("144-audio-peak-hold",i,b,draw)


@study(145, "stamp-card", "How many verified visits remain toward a stamp-card reward?", "취소 도장을 제외하면 보상까지 유효 방문이 몇 번 남을까?", "transactions", "remaining", "A filled circle counts as a completed visit unless crossed out. An empty circle is a future visit. Use the printed goal; stop at zero.")
def stamps(i,b):
    total=6+i%4;cancelled={1} if b else set();goal=8+i%3
    def draw(p,t):
        board(t,"Workshop stamp card",f"Reward after {goal} valid visits. X cancels a stamped visit.")
        for j in range(12):
            x,y=121+116*(j%6),214+128*(j//6)
            p.ellipse((x-36,y-36,x+36,y+36),fill="#4b727c" if j<total else "white",outline="#26424b",width=3)
            if j in cancelled:
                for dy in [1,-1]:p.line((x-31,y-31*dy,x+31,y+31*dy),fill="#ffdd86",width=8)
    return "Use the photographed card to complete the reward counter.",csv_rows([max(0,goal-total+len(cancelled))]),image_for("145-stamp-card",i,b,draw)


@study(146, "share-and-total", "Did the number of walk-ins rise when the chart share changed?", "비율 그래프가 바뀌었을 때 방문자 실인원도 늘었을까?", "data", "first,second,trend", "Use each bar's printed total and the walk-in share to recover counts for both weeks. Give UP, DOWN or SAME for the change in count.")
def bars(i,b):
    total1=100+20*i;total2=(total1//2 if b else total1)
    ratios=[40,60]
    def draw(p,t):
        board(t,"Visit mix","Blue = walk-in    Grey = booked")
        for j,(total,share) in enumerate(zip([total1,total2],ratios)):
            y=190+130*j;t(47,y,"Week "+str(j+1),25);t(565,y,f"{total} total visits",23)
            p.rectangle((50,y+44,765,y+99),fill="#e0e5e6");p.rectangle((50,y+44,50+715*share//100,y+99),fill="#216781")
            t(120,y+70,f"{share}%",24,"white",anchor="mm")
    a=total1*40//100;c=total2*60//100
    return "Read the two-week desk chart.",csv_rows([a,c,"UP" if c>a else "DOWN" if c<a else "SAME"]),image_for("146-share-and-total",i,b,draw)


@study(147, "shelf-tag-price", "Which price on this shelf tag applies to one item?", "진열 가격표에서 낱개 하나에 실제로 적용되는 가격은?", "transactions", "cents", "Read the shelf tag. This customer buys exactly one item, has the required membership, and has no other discount. Report the checkout amount in integer cents.")
def tag(i,b):
    normal=345+25*i;promo=normal-55-i;minimum=1 if b else 2
    def draw(p,t):
        board(t,"Shelf label","Pantry aisle / member promotion")
        p.rectangle((75,132,762,449),fill="white",outline="#364b51",width=3)
        t(107,162,f"Regular   ${normal/100:.2f} each",29)
        t(105,225,f"${promo/100:.2f}",72,"#973e20")
        t(392,255,"each for members",30)
        t(109,342,f"Minimum purchase: {minimum} item"+("s" if minimum!=1 else ""),29)
        t(109,396,"Unit reference price shown separately: 0.91 per 100 g",21)
    return "The customer presents the attached label at checkout.",csv_rows([promo if b else normal]),image_for("147-shelf-tag-price",i,b,draw)


@study(148, "floor-grid", "How long is the shortest open route across the venue floor?", "폐쇄된 칸을 피해 건너는 최단 경로는 몇 걸음일까?", "schedules", "steps", "Move one square up, down, left or right per step. Dark squares are closed. From S reach E in the fewest steps. Give NONE if disconnected.")
def floor(i,b):
    width=7; height=5
    wall=2+i%3;gate=(i+1)%height
    sy=i%height;ey=(i*2+1)%height
    grid=[['.' for _ in range(width)] for _ in range(height)]
    for y in range(height):
        if y!=gate or b:grid[y][wall]='#'
    start=(0,sy);end=(6,ey);grid[sy][0]='S';grid[ey][6]='E'
    def draw(p,t):
        board(t,"Venue floor","S = entrance    E = exit    Dark = closed")
        for y,row in enumerate(grid):
            for x,value in enumerate(row):
                x0,y0=185+x*65,133+y*65
                p.rectangle((x0,y0,x0+62,y0+62),fill="#354754" if value=='#' else "white",outline="#83949a",width=2)
                if value in "SE":t(x0+32,y0+31,value,30,anchor="mm")
    distance=shortest(grid,start,end)
    return "Use the route map attached to the venue note.",csv_rows(["NONE" if distance is None else distance]),image_for("148-floor-grid",i,b,draw)


@study(149, "scale-indicator", "What net weight should be entered from the packing scale?", "포장 저울의 표시 모드에 따라 순중량을 얼마로 기록할까?", "transactions", "net_grams", "Record the contents only. NET means the container has already been subtracted. GROSS includes the container. All readings are grams.")
def scale(i,b):
    weight=382+37*i;tare=42+3*i
    def draw(p,t):
        board(t,"Dispatch scale","Packing bench / tare set from today's empty tray")
        p.rounded_rectangle((80,152,753,361),radius=16,fill="#dce9e0",outline="#354f43",width=4)
        t(120,177,"MODE: "+("NET" if b else "GROSS"),31)
        t(367,275,f"{weight} g",68,anchor="mm")
        t(106,404,f"Empty tray: {tare} g",29)
    return "Read the mode and the weight on the scale display.",csv_rows([weight if b else weight-tare]),image_for("149-scale-indicator",i,b,draw)


@study(150, "posted-sign", "Is the exported venue sign complete enough to post?", "내보낸 안내 표지에 방문객에게 필요한 정보가 모두 남았을까?", "files", "decision,missing", "The receiving desk posts an image only when the event date, start time and room are all readable in the delivered image. A source note is not proof of visibility. Return POST and NONE, or HOLD and the missing field (DATE, TIME or ROOM).")
def sign(i,b):
    name=["Open studio","Book exchange","Coffee talk","Small press fair","Choir practice","Map workshop"][i]
    values={"DATE":f"June {10+i}", "TIME":f"{12+i}:30", "ROOM":f"Hall {chr(65+i)}"}
    missing=list(values)[i%3]
    order=[k for k in values if k!=missing]+[missing]
    def draw(p,t):
        board(t,"Noticeboard print",name)
        p.rectangle((80,135,756,468),fill="white",outline="#3c5864",width=3)
        for j,k in enumerate(order):
            y=170+96*j;t(119,y,k,21,"#526877");t(298,y-3,values[k],35)
        if b:p.rectangle((84,351,752,464),fill="white")
    return ("Design brief lists "+", ".join(values.values())+". Review the attached delivered sign.",csv_rows(["HOLD",missing] if b else ["POST","NONE"]),image_for("150-posted-sign",i,b,draw))
