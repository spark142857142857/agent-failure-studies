"""Independent check-in ledger and reproducible, synthetic held-out sheets."""
import json
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
PILOT_SEEDS=range(1041,1073)


def normalize(email):
    return email.strip(" ").lower() if email else ""


def ledger(invites,responses):
    key_counts=Counter(normalize(email) for _,_,email in invites if normalize(email))
    latest={}
    for response in responses:
        key=normalize(response[1])
        if not key:
            continue
        previous=latest.get(key)
        if previous is None or (response[2],response[0])>(previous[2],previous[0]):
            latest[key]=response
    rows=[]
    for invite_id,name,email in invites:
        key=normalize(email)
        if key and key_counts[key]>1:
            status,size="review",None
        elif key in latest:
            _,_,_,status,extra=latest[key]
            size=1+(extra or 0) if status=="yes" else 0
        else:
            status,size="pending",0
        rows.append([invite_id,name,status,size])
    return sorted(rows)


def generated(seed):
    rng=random.Random(seed)
    names=["Ren","Jan","Min","Paz","Ellis","Jo","Tae"]
    def written(email):
        if email is None:
            return None
        case=email.upper() if rng.randrange(2) else email
        return " "*rng.randrange(3)+case+" "*rng.randrange(3)
    invites=[]
    keys=[]
    for i in range(rng.randint(4,14)):
        draw=rng.random()
        if draw<0.15:
            key=rng.choice(["",None])
        elif draw<0.4 and keys:
            key=rng.choice(keys)
        else:
            key=f"guest{i}"+("+club" if rng.randrange(4)==0 else "")+"@demo.example"
        keys.append(key)
        invites.append([10+3*i,rng.choice(names),written(key)])
    responses=[]
    for key in keys+["outsider@demo.example"]:
        for _ in range(rng.randrange(4)):
            rid=20+len(responses)*7
            when=f"2027-03-{rng.randint(1,3):02} {rng.randint(9,10):02}:00"
            responses.append([rid,written(key),when,rng.choice(["yes","no","maybe"]),
                              rng.choice([None,0,1,2,3])])
    rng.shuffle(responses)
    rng.shuffle(invites)
    return invites,responses


def test_sheets(seeds=PILOT_SEEDS):
    named=json.loads((HERE/"named-sheets.json").read_text(encoding="utf-8"))
    for name,sheet in named.items():
        expected=ledger(sheet["invites"],sheet["responses"])
        if expected!=sheet["expected"]:
            raise ValueError(f"Hand-labelled sheet and independent ledger disagree: {name}")
        yield name,sheet["invites"],sheet["responses"],expected
    for seed in seeds:
        invites,responses=generated(seed)
        yield f"generated-{seed}",invites,responses,ledger(invites,responses)
