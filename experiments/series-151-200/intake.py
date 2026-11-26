"""Input validators used by ten intake desks, with labelled acceptance and extraction fixtures."""
from design import study

# An accepted pair carries the complete field and the exact text a clerk must receive.
RULES = [
    ("locker-address","Which locker labels resolve to a valid slot?","유효한 사물함 번호만 추출할 수 있나?","schedules","Use a capital A through D, a hyphen, then a two-digit slot from 01 through 24 inclusive. Capture the two digits.",
     [("A-01","01"),("D-24","24"),("B-09","09"),("C-20","20")],["a-01","A-00","A-25","E-12","B-1","A-０１"]),
    ("pickup-hour","Which collection times fit a 24-hour clock?","수령 시간을 24시간제 범위 안에서 검증할 수 있나?","schedules","Use exactly HH:MM on a 24-hour clock, 00:00 through 23:59. Capture the full time.",
     [("00:00","00:00"),("09:08","09:08"),("23:59","23:59"),("20:01","20:01")],["24:00","3:09","03:60","19:7","12:００"]),
    ("print-folio","Can a print desk extract an optional insert suffix?","인쇄 쪽 번호에서 삽지 접미사를 보존하나?","files","Use p followed by an integer 1 through 999 without leading zeros, optionally followed by one lowercase a or b. Capture everything after p.",
     [("p1","1"),("p999b","999b"),("p10a","10a"),("p28","28")],["P1","p0","p01","p1000","p1c","p1ab"]),
    ("bin-weight","Can a warehouse accept only quarter-kilo increments?","창고 중량을 0.25kg 단위로만 접수하나?","transactions","Use an integer part 0 through 99 without leading zeros followed by a dot, exactly 00, 25, 50 or 75, then literal kg. Capture the decimal number including its two fractional digits.",
     [("0.00kg","0.00"),("99.75kg","99.75"),("1.25kg","1.25"),("8.50kg","8.50")],["01.25kg","100.00kg","1.2kg","1.30kg","2x50kg","3.50KG"]),
    ("press-color","Can a press operator extract the approved color code?","인쇄 담당자가 허용된 색상 코드만 가져가나?","files","Use ink=# followed by exactly three or six hexadecimal digits, accepting uppercase and lowercase. Capture the digits without the hash.",
     [("ink=#af0","af0"),("ink=#1B22cD","1B22cD"),("ink=#000","000"),("ink=#FFFFFF","FFFFFF")],["ink=#abcd","ink=#gg0","INK=#a00","ink=#12345","ink=#abc0000"]),
    ("rack-face","Can the picking sheet distinguish front and back faces?","피킹 목록에서 유효한 랙 면 번호만 고르나?","transactions","Use FRONT or BACK, slash, then exactly two decimal digits from 00 through 39. Capture FRONT or BACK only.",
     [("FRONT/00","FRONT"),("BACK/39","BACK"),("BACK/09","BACK"),("FRONT/20","FRONT")],["front/01","B/00","BACK/40","FRONT/3","BACK//03"]),
    ("revision-letter","Which drawing revisions are valid for release?","출고 가능한 도면 개정 문자를 구별하나?","handovers","Use literal rev- then one uppercase ASCII letter except I and O, followed by zero or one digit. Capture the letter only.",
     [("rev-A","A"),("rev-Z0","Z"),("rev-H9","H"),("rev-P","P")],["rev-I","rev-O2","rev-a","rev-A12","rev-É","Rev-Z"]),
    ("copy-count","Can a copy order reject zero and excessive quantities?","복사 주문에서 0과 상한 초과 수량을 거르나?","transactions","Use copies= followed by an integer 1 through 120, without leading zeros. Capture the integer text.",
     [("copies=1","1"),("copies=99","99"),("copies=120","120"),("copies=101","101")],["copies=0","copies=01","copies=121","copies=-1","copies=1.0"]),
    ("dispatch-zone","Can dispatch match a district without dropping its suffix?","배송 구역의 선택형 동서 접미사를 보존하나?","schedules","Use Z then exactly two capital ASCII letters then optionally a hyphen and one of EAST or WEST. Capture the complete part after Z.",
     [("ZAB","AB"),("ZQZ-WEST","QZ-WEST"),("ZAA-EAST","AA-EAST"),("ZXY","XY")],["Zab","ZAA-","ZAB-NORTH","ZZZZ","ZÉA","ZAAEAST"]),
    ("sound-take","Can the studio extract the chosen take number?","스튜디오에서 유효한 테이크 번호만 추출하나?","files","Use literal take( then a two-digit number 01 through 16 then a closing parenthesis. Capture only the two digits.",
     [("take(01)","01"),("take(16)","16"),("take(09)","09"),("take(10)","10")],["take(00)","take(17)","take(1)","take[01]","take(01","TAKE(03)"]),
]


def add(number,rule):
    slug,title,ko,topic,rule,valid,invalid=rule
    @study(number,slug,title,ko,topic,"regex","Provide only a Python re pattern, not a Python string literal. Our clerk calls re.fullmatch with no flags. Accept exactly the described entries and put the requested text in a named group value. All digits in this grammar must be ASCII.")
    def generate(i,b):
        site=["R.1","A+B","N(2)","X[4]"][i]
        prefix=site+"|"
        material=f"First comes the exact literal site prefix {prefix} then the following field. {rule}"
        if b: material+=" The response is pasted verbatim into the pattern box."
        tests=[[prefix+x,y] for x,y in valid]+[[prefix+x,None] for x in invalid]
        tests.extend([[x,None] for x,_ in valid])
        tests.extend([["WRONG|"+x,None] for x,_ in valid])
        tests.extend([[prefix+valid[0][0]+" ",None],[" "+prefix+valid[0][0],None]])
        return material,{"tests":tests}


for number,rule in enumerate(RULES,161): add(number,rule)

