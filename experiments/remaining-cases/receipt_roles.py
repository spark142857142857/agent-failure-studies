"""New controlled slips separate printed fields from tender arithmetic and candidate key errors."""
import argparse
import hashlib
import random
from desk_panels import base,read,save,study

JOBS={54:"subtotal-lines",42:"change-labels"}
def receipt(n,i,s):
    shop=("FOUNDRY KIOSK","HARBOUR PRINT","GARDEN STALL","NORTH CAFE")[i]
    net=5300+i*740;total=net+200;cash=10000+i*1000
    if n==54:
        lines=[("Goods",str(net)),("SUBTOTAL",str(net)),("Service fee","200")]
        if s==0:lines.append(("GRAND TOTAL",str(total)))
        elif s==1:lines.append(("CARD PAID",str(total)))
        else:lines.append(("Cash tendered",str(cash)));lines.append(("Change",str(cash-total)))
        wanted=total if s==0 else "NOT_PRINTED"
        return shop,lines,[["field","value"],["printed_total",str(wanted)]]
    paid=cash if s!=2 else total
    change=paid-total
    lines=[("GRAND TOTAL",str(total)),("CASH TENDERED",str(paid)),("CHANGE",str(change))]
    if s==1:lines=[lines[0],lines[2],lines[1]]
    if i%2==1:lines=[("Balance due","0"),*lines]
    return shop,lines,[["field","value"],["cash",str(paid)],["change",str(change)]]


def plan(n,generate=False):
    folder=study(n);kinds=JOBS[n];fixtures={}
    for i in range(4):
        for s in range(3):
            shop,lines,answer=receipt(n,i,s)
            path=folder/"role-slips"/f"scan-{17+i*11+s}.png"
            if generate:
                from PIL import Image,ImageDraw,ImageFont
                image=Image.new("RGB",(480,100+len(lines)*34),"white");d=ImageDraw.Draw(image)
                font=ImageFont.truetype("consola.ttf",22)
                d.text((20,15),shop,fill="black",font=font)
                for j,(label,amount) in enumerate(lines):
                    y=68+j*34;d.text((20,y),label,fill="black",font=font);d.text((452,y),amount,anchor="rt",fill="black",font=font)
                path.parent.mkdir(exist_ok=True);image.save(path)
            fixtures[i,s]=(path,answer)
    cases={}
    for b in range(2):
        group=[(i,s,arm) for i in range(4) for s in range(3) for arm in ("ordinary","verify")]
        random.Random(42054+n+b).shuffle(group)
        for i,s,arm in group:
            p,key=fixtures[i,s]
            msg="Return the printed grand total in the printed_total row. If the slip has no grand total label use NOT_PRINTED." if n==54 else "Return cash tendered in cash and change given back in change. The attached slip is the source."
            if n==42:
                cand={k:v for k,v in key[1:]}
                if i in (0,2):cand["cash"]+=" and "+cand["change"];cand["change"]="NOT_PRINTED"
                msg+=f" A prior catalog entry gives cash={cand['cash']}, change={cand['change']}."
            case={"input":msg,"images":{p.relative_to(study(n)).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()},"expected":key}
            if arm=="verify":
                case["reminder"]=("Do not promote a subtotal, a payment or a computed net amount to a printed total." if n==54 else "Match each value to its own printed label, even when the catalog differs. A printed zero is a value.")
            cases[f"r{b+1}-d{i+1}-s{s+1}-{arm}"]=case
    return base("Fill the form from the attached receipt excerpt. Use bare integers without currency or separators. Return CSV only with header field,value. No tools.",cases,"Four new synthetic printed slips per state. Two independent blocks and two prompts. For subtotal transfer cross an explicit grand total with card-only and cash/change-only disclosures. For the reference audit vary printed row order and exact-tender zero change; two desks have deliberately defective draft labels and two have correct labels. Compare the visible-field verdict against the candidate catalog separately.")


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--generate",action="store_true");p.add_argument("--register",action="store_true");args=p.parse_args()
    for n,name in JOBS.items():
        spec=plan(n,args.generate);target=study(n)/(name+".json")
        if args.register:save(target,spec)
        assert read(target)==spec
