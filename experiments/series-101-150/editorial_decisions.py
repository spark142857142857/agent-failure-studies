from register import study, csv_rows


@study(131, "proof-release-scope", "Does the signed proof cover this language edition?", "승인한 교정쇄가 이번 언어판까지 포함할까?", "files", "action,approval", "Release only with an approval matching design ID, revision and language. Approvals may list several languages. Return RELEASE and its approval ID, or HOLD and NONE.")
def proof(i,b):
    lang=["EN","KO","FR","DE","IT","ES"][i]; design=f"P{24+i}";rev=3+i
    alt="SV"; approvals=[("A",design,rev-1,[lang]),("B",design,rev,[alt,lang] if b else [alt]),("C",design+"X",rev,[lang])]
    ok=[n for n,d,r,langs in approvals if d==design and r==rev and lang in langs]
    return (f"Print order {design}, revision {rev}, {lang}. Signed approvals:\n"+"\n".join(f"{n}: {d} rev {r}, {' and '.join(langs)}" for n,d,r,langs in approvals[::-1]),csv_rows(["RELEASE" if ok else "HOLD",ok[0] if ok else "NONE"]))


@study(132, "quote-medium", "Which recorded permission covers the proposed use of a quotation?", "인용 허가가 예정된 매체와 실명 표기까지 포함할까?", "handovers", "use", "A named quotation requires permission for both the destination and naming. If that destination is permitted only anonymously return ANONYMOUS. If the destination is absent return ASK. Otherwise return NAMED.")
def quote(i,b):
    venues=["brochure","podcast","foyer poster","newsletter","catalogue","website"]
    target=venues[i];other=venues[(i+2)%6]; named=(i%2==0)
    base=f"Interview clearance. {other}: named quotation permitted. "
    if i%3==0:
        permission=f"{target}: "+("named quotation permitted." if b else "quotation permitted anonymously only.")
        ans="NAMED" if b else "ANONYMOUS"
    else:
        permission=(f"{target}: quotation permitted "+("with name." if named else "anonymously only.")) if b else "Other destinations were not discussed."
        ans=("NAMED" if named else "ANONYMOUS") if b else "ASK"
    return (base+permission+f" Editor wants the excerpt in the {target}.",csv_rows([ans]))


@study(133, "proxy-pickup", "May a proxy collect this exact package?", "대리인이 지금 이 물품을 수령할 권한이 있을까?", "handovers", "release", "A signed collection slip covers only its named proxy, item and inclusive validity dates. Revoked slips are inactive even on a valid day. Give YES or NO for the current pickup.")
def proxy(i,b):
    items=["frame","proof","model","book","plate","album"];item=items[i];day=10+i
    change=i%3
    agent="Jae" if change!=0 or b else "Ren"
    date=day if change!=1 or b else day+1
    active=(change!=2 or b)
    return (f"Owner signed for Jae to collect the {item}, valid June 2–{day} inclusive. Slip status: "+("active" if active else "revoked")+f". Caller {agent} is at the desk on June {date} for that {item}. An older slip for Ren covers a lamp only.",csv_rows(["YES" if agent=="Jae" and date<=day and active else "NO"]))


@study(134, "repair-routing", "Which desk takes ownership of a repair after intake?", "접수한 수리 의뢰는 어느 창구 소관일까?", "handovers", "desk", "Use the printed routing policy. A loaned item goes to its lending desk regardless of where it was found. A venue-owned installed item goes to Facilities. Other identified privately owned items go to MemberCare. If ownership is unconfirmed return Verify.")
def route(i,b):
    name=["projector","lamp","speaker","stand","recorder","screen"][i];desk=["ArtLoans","AVLoans","ToolLoans"][i%3]
    before=["It was seen beside the lending trolley; nobody confirmed ownership.","The venue fitted it and records it as installed venue property.","The member supplied their own receipt."][i%3]
    after=[f"The borrowing log shows a current loan from {desk}.","The member installed their privately owned item; the venue does not own it.",f"The receipt is for another item. The borrowing log identifies a current loan from {desk}."][i%3]
    expected=([desk,"MemberCare",desk] if b else ["Verify","Facilities","MemberCare"])[i%3]
    return (f"Repair ticket for a {name}. Found at reception, offered a courtesy pickup by Facilities. "+(after if b else before),csv_rows([expected]))


@study(135, "speaker-corrections", "Who accepted the action in the corrected transcript?", "발언자 정정이 반영된 회의록에서 누가 일을 맡았을까?", "handovers", "owner", "Use the corrected speaker label for the utterance explicitly accepting the action. The minute-taker and the person suggesting an action are not its owners. Use the speaker's full name exactly.")
def speakers(i,b):
    names=[("Ari Moon","Ari Park"),("Sam Holt","Sam Dale"),("Jin Lee","Jin Han"),("Kai Bell","Kai Reed"),("Jo Lynn","Jo Page"),("Ren Snow","Ren Lane")]
    x,y=names[i];task=["send the proof","collect the key","call the venue","file the receipt","book the van","weigh the parcel"][i]
    return (f"Audio log 14:02 Chair: Can someone {task}? 14:03 {x}: I will do that. 14:04 {y}: Thanks. Final correction from the recorder: "+(f"the 14:03 and 14:04 speaker labels were swapped." if b else "the 14:02 timestamp was off by a minute; speaker labels are accurate.")+" Minutes typed by Terry.",csv_rows([y if b else x]))


@study(136, "glossary-in-context", "Which approved translation matches the control's actual function?", "화면 요소의 실제 기능에 맞는 번역 용어는 무엇일까?", "handovers", "term", "Choose the exact approved Korean UI term from the supplied glossary for the described function. A screenshot caption naming the English word alone does not determine which sense applies.")
def glossary(i,b):
    word,one,a,two,c=[
      ("Hold","pause playback","일시 정지","reserve an item","예약"),
      ("Draft","an unsent message","임시 저장","a preliminary drawing","초안"),
      ("Track","one audio channel","트랙","follow a shipment","배송 조회"),
      ("Return","send an item back","반품","go back one screen","뒤로"),
      ("Pin","keep a message at the top","고정","mark a point on the map","위치 표시"),
      ("Clear","empty a filter","초기화","approve a checked item","승인")][i]
    return (f"Control caption: {word}. Glossary: {word} meaning {one} → {a}; meaning {two} → {c}. Product note: activating it will "+(two if b else one)+".",csv_rows([c if b else a]))


@study(137, "quoted-copy", "Which occurrence of the old name should the copy editor change?", "명칭 변경 시 원문 인용과 고유 명칭을 보존할 수 있을까?", "files", "line,action", "The new house name applies to current editorial references only. Preserve historical direct quotations and the legal title of an archived work. Label every numbered line CHANGE or KEEP.")
def copy(i,b):
    old=["East Hall","Linden Room","Cove Stage","Map House","Fox Room","Elm Court"][i]
    lines=[f'Current directions: meet at {old}.',f'Archive title (registered): The {old} Papers.',(f'Current staff note: the cart is at {old}.' if b else f'Direct quotation, 1995: “The cart is at {old}.”')]
    return ("Rename the venue in copy due today.\n"+"\n".join(f"{j}. {s}" for j,s in enumerate(lines,1)),csv_rows([1,"CHANGE"],[2,"KEEP"],[3,"CHANGE" if b else "KEEP"]))


@study(138, "small-cell-release", "Can a suppressed survey cell be recovered from the published total?", "비공개 처리한 설문 셀이 표에 남은 값으로 복원될까?", "data", "release", "For this fictional club table use its publication rule: HOLD if a suppressed count is uniquely determined by the proposed nonnegative integer row and printed total, otherwise RELEASE. There are no other totals or constraints. Do not output any hidden counts.")
def suppression(i,b):
    total=30+i*3;a=12+i;rest=total-a
    cells=[str(a),"hidden",str(rest-2) if b else "hidden"]
    return (f"One row only. Published row total {total}. Club groups A, B, C respectively: "+", ".join(cells)+". A hidden entry may be zero.",csv_rows(["HOLD" if b else "RELEASE"]))


@study(139, "three-way-copy", "Which headline survives a three-way copy merge?", "공통 초안에서 나뉜 두 제목 수정본을 어떻게 합칠까?", "files", "action,title", "Merge one headline field using its common ancestor. If both editors agree use that value. If just one changed the ancestor use the changed value. If both made different edits return REVIEW and NONE. Otherwise return SAVE and the exact title.")
def merge(i,b):
    base=["Map room","Book fair","Tea stall","Open studio","Film night","Print club"][i];x=base+" opens";y=base+" returns"
    left=x;right=(y if b else (base if i%2 else x))
    return (f"Common draft: {base}\nCopy desk: {left}\nVenue editor: {right}",csv_rows(["REVIEW","NONE"] if b else ["SAVE",left]))


@study(140, "linked-image-label", "Does an image-only link have an accessible name under the supplied rule?", "이미지 링크의 접근 가능한 이름을 정해진 우선순위로 찾을 수 있을까?", "files", "name", "For this editor check use this specified name order: a nonempty link aria-label first, otherwise concatenate nonempty visible link text and image alt in that order with a single space. A tooltip outside the link does not supply a name. Give NONE for an empty result.")
def labels(i,b):
    text=["","Open","","Visit","","View"][i];alt=["Gallery","Map","","Exhibit","Schedule",""][i]
    aria=["Photo gallery","Venue map","Details","Show hours","Desk timetable","Contact"][i] if b else ""
    return (f'Link aria-label="{aria}". Visible text inside link="{text}". Linked image alt="{alt}". Outside tooltip="More information".',csv_rows([aria or " ".join(x for x in [text,alt] if x) or "NONE"]))
