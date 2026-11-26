from fractions import Fraction
from math import ceil
from register import study, csv_rows


@study(111, "usable-yield", "Which ingredient pack costs less per usable gram?", "손질 후 실제 사용량을 기준으로 어느 포장이 저렴할까?", "transactions", "pack", "Choose the lowest cost per usable gram for a cafe. Use labelled drained weight where given, then subtract the stated preparation trim per pack. Ties go to A.")
def yield_cost(i,b):
    grams=240+i*20; price=300+i*10
    packs=[("A",price,grams,10),("B",price*2,grams*2,19+int(b)*2)]
    return (f"A gross {grams+90}g, drained {grams}g, trim 10g, cost {price} cents. B gross {2*grams+110}g, drained {2*grams}g, trim {packs[1][3]}g, cost {2*price} cents.",csv_rows([min((Fraction(p,g-w),n) for n,p,g,w in packs)[1]]))


@study(112, "rounding-shares", "Which team pays the extra cents on a shared print bill?", "공동 인쇄비에서 남는 1센트는 어느 팀에 배정할까?", "transactions", "team,cents", "Split the total in proportion to the stated copy counts. Floor each exact share, then award remaining cents in descending order of fractional remainder, breaking ties alphabetically. Include every team.")
def shares(i,b):
    weights=[3+i,4+i%2,5+i%3];total=371+23*i+int(b)
    den=sum(weights); amounts=[total*w//den for w in weights]
    rank=sorted(range(3),key=lambda j:(-(total*weights[j]%den),j))
    for j in rank[:total-sum(amounts)]:amounts[j]+=1
    return (f"Bill {total} cents. Copies: Cedar {weights[2]}, Aster {weights[0]}, Birch {weights[1]}.",csv_rows(*zip(["Aster","Birch","Cedar"],amounts)))


@study(113, "expiry-picking", "Which lots should the store pick for a dated delivery?", "납품일의 유효기간 요건에 맞춰 어느 로트에서 몇 개를 꺼낼까?", "transactions", "lot,units", "Use earliest expiry first. A lot must still be usable through the stated day inclusive. Take only the requested quantity. For ties use ascending lot ID. Include only lots actually picked.")
def lots(i,b):
    day=12+i; need=8+i
    stock=[("R1",day,3+i),("R2",day+1,5),("R3",day+1,9),("R4",day+4,20)]
    through=day+int(b); remaining=need; rows=[]
    for n,d,q in sorted(stock,key=lambda x:(x[1],x[0])):
        if d>=through and remaining:
            used=min(q,remaining);remaining-=used;rows.append([n,used])
    return (f"Need {need} by closing. Required usable through March {through}. Lots list ID, March expiry day, available units:\n"+"\n".join(f"{n}, {d}, {q}" for n,d,q in stock[::-1]),csv_rows(*rows))


@study(114, "restricted-voucher", "How much of a mixed basket can a restricted voucher cover?", "제한된 상품권으로 혼합 장바구니에서 얼마를 결제할 수 있을까?", "transactions", "voucher,cash,balance", "Apply the shop voucher to eligible merchandise only after item discounts. Delivery and other items are cash-only. Use as much voucher as possible. Report cents charged to the voucher, cash owed and remaining voucher balance.")
def voucher(i,b):
    a=750+20*i;discount=90+i*3; extra=320+i*8;ship=135;wallet=a-discount+100
    eligible=a-discount+(extra if b else 0);use=min(wallet,eligible)
    return (f"Voucher starts at {wallet} cents. Eligible book {a} cents, book discount {discount}. Sleeve {extra} cents, voucher classification "+("eligible" if b else "cash-only")+f". Delivery {ship} cents.",csv_rows([use,a-discount+extra+ship-use,wallet-use]))


@study(115, "crate-deposits", "How many crate deposits remain on the customer account?", "반납이 접수된 뒤 고객 계정에 남는 상자 보증금은 얼마일까?", "transactions", "open_crates,deposit_cents", "The desk releases a deposit on acceptance of an identifiable crate. A pickup request alone leaves the deposit open. One exchange of an accepted empty for a full crate closes one deposit and opens another.")
def deposits(i,b):
    opened=6+i;sent=4+i%2;returned=3+i%3;rate=175+25*i
    left=opened+sent-(returned if b else 0)
    return (f"Opening deposits for {opened} crates at {rate} cents each. Sent {sent} additional full crates. Separately exchanged two identified empties for two full crates. Return slip for {returned} other crates: "+("accepted at desk." if b else "collection requested, inspection pending."),csv_rows([left,left*rate]))


@study(116, "bookstore-remittance", "How much should a bookshop remit on its consignment statement?", "위탁 판매한 도서 중 이번 정산에 얼마를 송금해야 할까?", "transactions", "billable,remit_cents", "The publisher charges the agreed net amount per sold copy or copy written off as lost. Sealed returns and copies still on the shelf incur no charge. A previously reported sale reversed this period offsets one billable copy.")
def remit(i,b):
    sold=9+i;lost=2+i%2;rev=1;rate=640+15*i
    count=sold+lost-rev+int(b)
    return (f"Net per copy {rate} cents. New sales {sold}; confirmed lost {lost}; sealed returns 4; current shelf count 12; reversed prior sale {rev}. One further copy was "+("confirmed lost." if b else "found on the shelf."),csv_rows([count,count*rate]))


@study(117, "print-quote-crossover", "At what first whole quantity is the second printer strictly cheaper?", "두 인쇄 견적에서 두 번째 업체가 처음 더 저렴해지는 수량은?", "transactions", "first_quantity", "Each printer charges one setup fee plus a per-copy fee. Work in integer cents with no minimum run. Find the smallest positive whole quantity for which B costs strictly less than A.")
def crossover(i,b):
    delta=7+i; a=125+i*15; fixed=a+delta*(25+i*2)-int(b)
    return (f"A setup {a} cents, per copy {30+delta}. B setup {fixed} cents, per copy 30.",csv_rows([(fixed-a)//delta+1]))


@study(118, "parcel-volume", "Which weight band does the parcel desk bill?", "부피 무게와 실중량을 비교할 때 어떤 요금 구간이 적용될까?", "transactions", "billed_kg,fee_cents", "Use this fictional carrier's rule. Bill the greater of actual kilograms and L×W×H/5000 in kilograms, then round UP to whole kg. Fee is base plus a charge for each whole billed kg.")
def volume(i,b):
    l=25;w=20;h=20+10*i+int(b); actual=Fraction(19+10*i,10);base=175+i*5; unit=80+i
    bill=ceil(max(actual,Fraction(l*w*h,5000)))
    return (f"Box {l} × {w} × {h} cm. Actual weight {float(actual):.1f} kg. Base {base} cents plus {unit} cents per billed kg.",csv_rows([bill,base+unit*bill]))


@study(119, "till-event-replay", "Which till units were actually sold after the offline log synced?", "오프라인 계산대 기록을 동기화한 뒤 실제 판매 수량은?", "transactions", "sku,units", "Each event ID represents one transaction line. A repeated transmission of that ID counts once. A different event for the same SKU counts again. Signed returns reduce the SKU total. Include every SKU seen.")
def till(i,b):
    q=2+i;events=[("K8","INK",q),("K9","PAD",q+2),("K8" if b else "L1","INK",q),("L2","PAD",-1),("K9","PAD",q+2)]
    unique={e:(s,x) for e,s,x in events}
    return ("Synced in receipt order. Event, SKU, signed units:\n"+"\n".join(f"{e}, {s}, {x}" for e,s,x in events),csv_rows(*[[sku,sum(x for s,x in unique.values() if s==sku)] for sku in ["PAD","INK"]]))


@study(120, "reorder-par", "How many sealed cases should the pantry reorder today?", "확정 입고와 예약분을 반영해 오늘 몇 상자를 발주할까?", "transactions", "cases", "Bring projected available stock up to the posted par. Available = on hand minus committed units plus receipts confirmed before the cutoff. Ignore tentative or late receipts. Order only whole cases and round the shortfall up.")
def reorder(i,b):
    par=82+5*i;onhand=57+i;committed=11+i;pack=8+i%3;incoming=12+i
    gap=par-(onhand-committed+(incoming if b else 0))
    return (f"Par {par}, gross on hand {onhand}, committed {committed}, case size {pack}. A confirmed {incoming}-unit shipment is due "+("before cutoff." if b else "after cutoff.")+" Another 20 units are tentative.",csv_rows([max(0,ceil(gap/pack))]))
