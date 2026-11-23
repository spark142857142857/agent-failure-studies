"""Check the published Korean ledgers by computing each traveller's balance separately."""
import json
from fractions import Fraction
from pathlib import Path


def settle(source):
    title,*lines = source.splitlines()
    people=title.removeprefix("참가자: ").split(", ")
    receipts=[]
    for line in lines:
        item,payer,raw,users=line.split(" | ")
        paid_by=payer.removesuffix(" 결제")
        participants=users.removeprefix("이용자: ").split(", ")
        assert paid_by in people and set(participants)<=set(people)
        assert len(participants)==len(set(participants))
        won=int(raw.removesuffix("원").replace(",",""))
        receipts.append((paid_by,won,participants))
    balances={}
    for name in people:
        paid=sum(won for payer,won,_ in receipts if payer==name)
        owed=sum(Fraction(won,len(users)) for _,won,users in receipts if name in users)
        net=paid-owed
        assert net.denominator==1
        balances[name]=str(int(net))
    assert sum(map(int,balances.values()))==0
    return balances


if __name__=="__main__":
    for proto in sorted(Path(__file__).resolve().parent.glob("*.json")):
        plan=json.loads(proto.read_text(encoding="utf-8"))
        for name,case in plan["cases"].items():
            assert settle(case["input"])==dict(case["expected"][1:]),name
        print(proto.name,len(plan["cases"]),"balances checked from the published receipts")
