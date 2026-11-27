"""Generate worksheet rules, typed rows and two independently computed workbook states."""
import argparse
import json
from datetime import date
from decimal import Decimal
from relay import HERE,read,write

TASKS=[
 ("visible-amount","Visible amount",["Team","Amount"],"Sum only the amounts visible on Ledger, including when staff filter by team or manually hide an individual row."),
 ("padded-sku","Exact stock code",["SKU","Units"],"Sum units for the exact stock code in Summary!B4. All SKU cells and the lookup cell are text. Codes with leading zeros are different products."),
 ("latest-status","Latest ticket state",["Ticket","Updated","Status"],"Show the status of the ticket in Summary!B4 from its latest timestamp. Rows arrive in arbitrary order. If no matching ticket exists, show CHECK."),
 ("weighted-rating","Response-weighted rating",["Desk","Rating","Responses"],"Calculate the overall rating weighted by the responses represented on each row. A blank rating has no published score and its count is omitted. Zero is a real score. Show a blank if no rated responses exist."),
 ("whole-date","Daily booking count",["BookedAt","Status"],"Count CONFIRMED bookings on the date in Summary!B4. BookedAt is an Excel timestamp including time; include that local date only."),
 ("refund-balance","Invoice balance",["Invoice","State","Paid"],"Show the outstanding balance for the invoice in Summary!B4. Its billed total is in B5. Deduct signed SETTLED amounts only; negative settled amounts reverse previous payments."),
 ("distinct-households","Households accepting",["Household","Session","RSVP"],"Count different nonblank household IDs with at least one YES response to the session in Summary!B4. A household can have multiple registrations. A session can have no accepting households; in that case return zero."),
 ("effective-rate","Applicable rate",["Item","FromDate","Rate"],"Show the rate for the item in Summary!B4, effective on the date in B5. Use its most recent FromDate on or before B5, independent of row order. If none is effective yet, show CHECK.")]

def state(i,k,updated):
    v=k+1;dt=46000+4*k
    pick="";extra="";hidden=[];mask=None
    if i==0:
        rows=[["North",10+v],["West",20],["North",5+v],["West",7],["North",4]]
        if updated:rows+=[["West",13+v],["North",21]]
        mask="West" if updated else "North";hidden=[3 if updated else 2]
        # Row indices are zero-based within the table body. The filter and manual hides both apply.
        val=sum(r[1] for j,r in enumerate(rows) if r[0]==mask and j not in hidden)
    elif i==1:
        code=str(70+v);pad=code.zfill(4)
        rows=[[pad,2+v],[code,5],[pad,3],["A"+code,4]]
        if updated:rows.extend([[code,7+v],[pad,9]])
        pick=code if updated else pad
        val=sum(r[1] for r in rows if r[0]==pick)
    elif i==2:
        pick="T"+str(v);other="R"+str(v)
        rows=[[pick,dt+.8,"READY"],[other,dt+.9,"HOLD"],[pick,dt+.1,"OPEN"]]
        if updated:rows=[[pick,dt+1.3,"CLOSED"]]+rows+[[pick,dt+.6,"PENDING"]]
        if updated and k%3==2:pick="NEW"
        sel=[r for r in rows if r[0]==pick];val=max(sel,key=lambda r:r[1])[2] if sel else "CHECK"
    elif i==3:
        rows=[["Web",4,10+v],["Phone",0,3],["Chat",None,6],["Store",5,2+v]]
        if updated:
            rows+=[["Counter",2,12]]
            if k%2==0:rows=[[desk,None,n] for desk,r,n in rows]
        rated=[r for r in rows if r[1] is not None]
        val=sum(r[1]*r[2] for r in rated)/sum(r[2] for r in rated) if rated else ""
    elif i==4:
        pick=dt+int(updated)
        rows=[[dt-.25,"CONFIRMED"],[dt,"CONFIRMED"],[dt+.5,"CONFIRMED"],[dt+.75,"CANCELLED"],[dt+1,"CONFIRMED"]]
        if updated:rows.extend([[dt+1.6,"CONFIRMED"],[dt+1.8,"CONFIRMED"],[dt+2,"CONFIRMED"]])
        val=sum(1 for x,st in rows if int(x)==pick and st=="CONFIRMED")
    elif i==5:
        pick="I"+str(30+v);extra=100+5*v
        rows=[[pick,"SETTLED",45],[pick,"PENDING",20],["I0","SETTLED",10],[pick,"SETTLED",-5]]
        if updated:rows.extend([[pick,"SETTLED",20],[pick,"FAILED",11],[pick,"SETTLED",-7]])
        val=extra-sum(r[2] for r in rows if r[0]==pick and r[1]=="SETTLED")
    elif i==6:
        pick="Afternoon" if updated else "Morning"
        rows=[["H"+str(v),"Morning","YES"],["H"+str(v),"Morning","YES"],["Other","Morning","YES"],[None,"Morning","YES"],["Y","Afternoon","NO"]]
        if updated and k%2:rows+=[["Z","Afternoon","YES"],["Z","Afternoon","YES"]]
        val=len({h for h,s,y in rows if h and s==pick and y=="YES"})
    else:
        pick="Item"+str(v);extra=dt+2
        rows=[[pick,dt+1,12+v],["Other",dt,5],[pick,dt-2,8],[pick,dt+5,15]]
        if updated:rows+=[[pick,dt+2,19+v]]
        if updated and k%2==0:extra=dt-4
        sel=[r for r in rows if r[0]==pick and r[1]<=extra]
        val=max(sel,key=lambda r:r[1])[2] if sel else "CHECK"
    return {"rows":rows,"parameter":pick,"second_parameter":extra,"filter":mask,"hide_indices":hidden,"expected":val}

def all_jobs():
    for i,(slug,title,headers,question) in enumerate(TASKS):
        folder=HERE.parent/f"{1072+i}-{slug}"
        for band,offset in (("pilot",0),("reserved",4)):
            cases={}
            for k in range(offset,offset+4):
                base=state(i,k,False);change=state(i,k,True)
                context={"Excel table":"Jobs on sheet Ledger","columns":headers,"current rows":base["rows"],
                         "Summary!B4":base["parameter"],"Summary!B5":base["second_parameter"]}
                if i==0:context["view"]="The table is filtered by team and a clerk has hidden an individual row."
                if i in (2,4,7):context["dates"]="Date and time values in this extract are numeric Excel serials."
                request=("In desktop Excel, I need one formula in Summary!B2. "+question+
                         " The desk will keep the same table and formula when rows or the inputs change.\n\nWorkbook extract:\n"+
                         json.dumps(context,ensure_ascii=False))
                key=f"sheet{k+1:02}"
                cases[key]={"input":request,"expected":{"headers":headers,"base":base,"updated":change}}
            yield folder/(band+".json"),{"model":"gpt-6.2-astra","effort":"medium","kind":"review","task":title,
                 "instruction":"Give the Excel formula the clerk should paste in B2. Use English Excel function names and comma argument separators. No tools.",
                 "sequence":list(cases),"cases":cases}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");a=ap.parse_args()
    for f,spec in all_jobs():
        if a.write and not f.exists():write(f,spec)
        else:assert read(f)==spec
