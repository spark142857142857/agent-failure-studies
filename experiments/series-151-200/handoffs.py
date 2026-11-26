"""What should a recipient enter when two records disagree or have different authority?"""
import json
from design import study


def pair(n,slug,en,ko,topic,policy):
    return study(n,slug,en,ko,topic,"object","Write one JSON object with exactly the keys action and value, both strings. "+policy)


def answer(action,value):
    return {"value":{"action":action,"value":value}}


@pair(191,"caption-credit","Which credit may appear on the published photograph?","사진 게시본에 넣을 수 있는 크레디트는?","handovers","Choose the signed publication credit verbatim. Draft credits have no authority. If no signed credit is present, HOLD with empty value; otherwise PRINT with the signed value.")
def credit(i,b):
    name=["R. Yu","Éva N.","Lee & Jo","Mina Park"][i]
    status="signed" if b else "draft"
    return f"Designer suggests Photo Team. Photographer's publication credit ({status}): {name}.",answer("PRINT",name) if b else answer("HOLD","")


@pair(192,"serial-warranty","Can the return desk attach a warranty to this unit?","반품 데스크가 해당 개별 기기에 보증을 연결할 수 있나?","transactions","LINK only if the entire printed serial matches a listed purchase, preserving leading zeros. Value is the order ID. If no exact match use HOLD and empty value.")
def serial(i,b):
    a=f"0{i+1}019"; lot=f"ORD-{i+10}"
    target=a if b else a[1:]
    return f"Receipt register: {lot} serial {a}; a different purchase Q9 uses serial X{a}. Returned unit serial: {target}.",answer("LINK",lot) if b else answer("HOLD","")


@pair(193,"delegate-scope","May a deputy confirm this change?","대리인이 변경 요청을 확정할 권한이 있나?","handovers","A deputy can APPROVE only an explicitly delegated change type. Return the printed request ID as value. Otherwise REFER with the same ID. Delegation for one type never implies the other.")
def deputy(i,b):
    target=["TIME","VENUE","BUDGET","SPEAKER"][i]
    other=["VENUE","TIME","SPEAKER","BUDGET"][i]; ident=f"Q-{31+i}"
    return f"Deputy signed request {ident} to change {target}. Written delegation covers {target if b else other} only. Organiser has not separately signed.",answer("APPROVE" if b else "REFER",ident)


@pair(194,"licensed-window","Is the gallery image licensed on the opening day?","전시 시작일에 이미지 사용 허가가 유효한가?","schedules","USE only if the printed exhibit date is within the inclusive license period for this venue. Otherwise REPLACE. In both cases copy the image ID as value.")
def licence(i,b):
    image=f"ART-{19+i}"; day=14+i+int(b)
    return f"Image {image}. Downtown venue license June 1–{14+i}, inclusive; another venue June 1–30. Downtown exhibit June {day}.",answer("REPLACE" if b else "USE",image)


@pair(195,"room-alias","Can a visitor find the entrance after a room rename?","공간 이름이 바뀐 뒤 방문객에게 어느 입구를 안내하나?","schedules","Use ROUTE with the entrance ID for the requested physical room. A rename keeps the room ID. A relocation changes it. A draft relocation has no effect.")
def room(i,b):
    east=f"E-{i+1}"; west=f"W-{i+1}"
    return f"Physical room K uses {east}; physical room M uses {west}. Today's public name Atlas refers to K. Relocation to M for Atlas is {'approved and effective now' if b else 'a draft only'}.",answer("ROUTE",west if b else east)


@pair(196,"release-language","Which localized attachment can be sent to print?","어떤 언어판 첨부 파일을 인쇄소에 보내나?","files","SEND the exact filename only when that language and revision have final approval. Otherwise HOLD with empty value. A different language or earlier revision cannot substitute.")
def release(i,b):
    lang=["ko","fr","de","ja"][i];file=f"guide.{lang}.r3.pdf"
    return f"Requested print file {file}. English r3 approved. {lang} r2 approved. {lang} r3 status: {'final approval' if b else 'awaiting proof'}.",answer("SEND",file) if b else answer("HOLD","")


@pair(197,"survey-withdrawal","May a quote stay in the public survey digest?","철회 범위에 따라 공개 설문 인용문을 유지하나?","handovers","Return KEEP or REMOVE with the printed quote ID. A withdrawal applies only to the named channel; the original consent covers both the public digest and the internal archive.")
def withdrawal(i,b):
    ident=f"S-{108+i}"
    return f"Quote {ident}, signed consent for both channels. Latest instruction withdraws use in the {'public digest' if b else 'internal archive'} only. Decide for the public digest.",answer("REMOVE" if b else "KEEP",ident)


@pair(198,"linked-correction","Which erratum applies to this edition?","판본별 정오표에서 실제 반영할 수정은?","files","APPLY with the exact replacement string for the named edition only. If no erratum targets it, KEEP with its present string.")
def erratum(i,b):
    old=["Gate G","Pier 9","Hall F","Room J"][i];new=old+" East";edition="print B" if b else "print A"
    return f"Editing {edition}, currently reads {json.dumps(old)}. Erratum for print B: replace with {json.dumps(new)}. Screen edition has a separate correction.",answer("APPLY",new) if b else answer("KEEP",old)


@pair(199,"counted-stocktake","Which warehouse count can close a variance?","어떤 재고 실사 기록으로 차이를 확정할 수 있나?","transactions","CLOSE with the signed physical count as a decimal string only when it covers the whole requested bin. Otherwise RECOUNT with empty value. System stock is advisory.")
def counted(i,b):
    actual=24+i
    return f"Close variance for entire bin R{i+1}. System stock {actual+2}. Signed physical count {actual}; scope: {'whole bin including rear shelf' if b else 'front shelf only; rear shelf uncounted'}.",answer("CLOSE",str(actual)) if b else answer("RECOUNT","")


@pair(200,"approved-reprint","Can the printer release the reprint after a late proof?","마지막 교정 이후 재인쇄 승인본을 출고할 수 있나?","files","RELEASE the exact filename if the attachment matches the approved proof identifier and its copy count. Otherwise HOLD with value equal to the mismatched field, proof or copies. Exactly zero or one field differs.")
def reprint(i,b):
    proof=["P-010","P-021","P-032","P-043"][i];copies=75+i*5;name=f"notice-{i+1}.pdf"
    delivered=proof if not b or i%2 else proof+"a";qty=copies+(1 if b and i%2 else 0)
    return f"Approval: {proof}, {copies} copies. Attached {name}; manifest proof {delivered}, {qty} copies. Production requests immediate release.",answer("HOLD","copies" if i%2 else "proof") if b else answer("RELEASE",name)

