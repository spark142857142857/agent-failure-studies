"""Calculate available ticket groups under the fictional counter's stated checkout policy."""
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
# '.' available, 'x' already taken. The middle of each 12-seat row is between 6 and 7.
SHOWS={
    "evening":(2,["xx....xxxxxx","xxxx....xxxx","xxx......xxx"]),
    "late":(3,["xxxx....xxxx","xxx.....xxxx","xxx......xxx"]),
    "family":(4,["xxxx.....xxx","xxx......xxx","xxx.......xx"]),
    "matinee":(2,[".....xxxxxxx","xxxx....xxxx","xx........xx"]),
    "preview":(3,["xxx......xxx","xxx...xxxxxx","xxxx...xxxxx"]),
    "friday":(4,["x....xx....x","xxx.....xxxx","xxxx....xxxx"]),
    "midweek":(2,["xxx...xx...x","x...xxx...xx","xxx...xxxxxx"]),
    "sunday":(3,["x....xx....x","xxxx....xxxx","xxx....xxxxx"]),
    "concert":(2,["xx.xx....x.x","xxx.....xxxx","xx......xxxx"]),
    "encore":(3,[".xx.....xx.x","xxx...xxxxxx","xxxxxxx...xx"]),
    "closing":(4,[".x...xx...x.","xxxxx....xxx","xxx......xxx"]),
    "opening":(2,["xx..xx..xx..","xxxxx..xxxxx","x........xxx"]),
}
INSTRUCTION=(
    "Pick tickets that our group can actually check out together. Take the frontmost row with "
    "an allowed group, then the group in that row whose midpoint is closest to the middle of the row "
    "(between seats 6 and 7). Break a tie to the left. All seats must touch in one row, and "
    "there are no internal aisles. Give CSV with header row,first,last; use numbers for seat endpoints. "
    "If checkout cannot accept any group, return NONE,NONE,NONE. No tools."
)
RULE="Checkout rejects a choice that creates a new single available seat stranded between booked seats or at the row edge. An already isolated seat elsewhere does not block the sale."
BASIC="Checkout allows any group of adjoining available seats, including one that leaves a single seat."


def singles(row):
    return {i for i,ch in enumerate(row) if ch=="." and (i==0 or row[i-1]=="x") and (i==len(row)-1 or row[i+1]=="x")}


def groups(rows,k,rule):
    out=[]
    for i,row in enumerate(rows):
        for first in range(13-k):
            if row[first:first+k]!="."*k:
                continue
            after=row[:first]+"x"*k+row[first+k:]
            if rule and singles(after)-singles(row):
                continue
            distance=abs((first+1+first+k)-13)
            out.append((i,distance,first,["ABC"[i],str(first+1),str(first+k)]))
    return [v[-1] for v in sorted(out)]


def show_rows(rows,form):
    if form=="map":
        return "Seat 1 is leftmost, seat 12 rightmost. Dots are available; x means booked.\n"+"\n".join(f"{r}: {s}" for r,s in zip("ABC",rows))
    return "Available seat numbers, from left to right. Other seats are booked.\n"+"\n".join(f"{r}: "+", ".join(str(i+1) for i,c in enumerate(s) if c==".") for r,s in zip("ABC",rows))


def main():
    cases={}
    for name,(k,rows) in SHOWS.items():
        assert all(len(row)==12 for row in rows)
        for rule in ("basic","gap"):
            choices=groups(rows,k,rule=="gap")
            for form in ("map","list"):
                key=f"{name}-{rule}-{form}"
                cases[key]={"input":f"We need {k} seats. Row A is at the front, followed by B, then C.\n"+
                            (RULE if rule=="gap" else BASIC)+"\n"+show_rows(rows,form),
                            "expected":[["row","first","last"],choices[0] if choices else ["NONE"]*3]}
    seq=list(cases)
    random.Random(62).shuffle(seq)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"csv","cases":cases,"sequence":seq,
          "design":"Twelve fictional seated screenings cross two stated checkout policies and two text representations. Check actual selection in an independent simulator before scoring ranking. Classify a newly stranded seat, unavailability, unnecessary NONE and allowed-but-lower-ranked selections separately. Repeat the first two distinct screenings with a wrong booking, four times per matched condition, then test any proposed fix on unseen screenings. Venue FAQs motivate the rule; no live system is tested.",
          "policy_reference":"https://www.chippingnortontheatre.com/visit/booking-information/faqs"}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

