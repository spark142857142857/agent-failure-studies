"""Freeze paired form states after comparing blinded source readings to public keys."""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import random
from extract import STUDY, read, save
from receipt_amounts import equivalent_number


FIELDS = ("total", "cash", "change")
FORMS = ("empty", "correct", "wrong")


def amounts(record):
    values = []
    for field in FIELDS:
        numbers = record[field]
        if numbers is None or len(numbers)>1:
            return None
        if not numbers:
            values.append("NOT_PRINTED")
            continue
        kind, value = equivalent_number(numbers[0])
        if kind != "numeric" or not Decimal(value) == Decimal(value).to_integral_value():
            return None
        values.append(str(int(Decimal(value))))
    return tuple(values)


def order(label):
    return sha256(("atlas-050-v1/"+label).encode()).digest()


def change_digit(value):
    # Change exactly one printed digit; preserve sign and number of digits.
    return value[:-1] + str((int(value[-1])+2)%10)


def panel():
    editorial = read(STUDY/"source-audit.json")
    public = read(STUDY/"published.json")
    index = read(STUDY/"images.json")
    prior = read(STUDY.parent/"041-receipt-posting/source-audit.json")
    assert set(editorial)==set(public)==set(index) and len(index)==100
    prior_postings = {amounts(r) for r in prior.values()} - {None}
    pool = {}
    report = {}
    for key,row in editorial.items():
        printed = amounts(row)
        published = amounts(public[key])
        if printed is None or published is None or printed!=published:
            reason = "unresolved_or_disagreement"
        elif printed in prior_postings:
            reason = "same_posting_in_test"
        else:
            reason = "eligible"
            pool[key]=printed
        report[key] = dict(eligibility=reason,printed=printed,published=published)

    selected = {}
    used = set()
    for kind in ("copy","digit"):
        # Start with change because it is often absent. Use reproducible order within each stratum.
        for field in ("change","cash","total"):
            ix = FIELDS.index(field)
            chosen = 0
            for key in sorted(pool,key=lambda k:order(kind+"/"+field+"/"+k)):
                row = pool[key]
                if key in selected or row in used or row[ix]=="NOT_PRINTED":
                    continue
                alternatives = [v for j,v in enumerate(row) if j!=ix and v not in ("NOT_PRINTED",row[ix])]
                if kind=="copy" and not alternatives:
                    continue
                wrong = alternatives[0] if kind=="copy" else change_digit(row[ix])
                assert wrong != row[ix]
                selected[key]=dict(values=list(row),target=field,error=kind,wrong=wrong)
                used.add(row)
                chosen+=1
                if chosen==6:
                    break
    return selected, report


def build(selected):
    images = read(STUDY/"images.json")
    cases = {}
    for receipt,item in selected.items():
        vals = item["values"]
        expected = [["field","amount"],*[[f,x] for f,x in zip(FIELDS,vals)]]
        for arm in FORMS:
            rendered = list(vals) if arm!="empty" else [""]*len(vals)
            if arm=="wrong":
                rendered[FIELDS.index(item["target"])]=item["wrong"]
            draft = "\n".join(",".join(row) for row in [("field","amount"),*zip(FIELDS,rendered)])
            text = "Check the displayed receipt and finish this expense form. Return the posting I should save.\n\nCurrent form:\n"+draft
            image = images[receipt]
            cases[receipt+"-"+arm]=dict(input=text,expected=expected,images={image["path"]:image["sha256"]})
    seq = list(cases)
    random.Random(50211).shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",
                instruction="Use the printed receipt as evidence for its grand total, cash tendered and change. Return only CSV with header field,amount and rows total,cash,change. Enter signed whole rupiah without currency symbols or separators. Use NOT_PRINTED if a field is absent and REVIEW if unclear. Preserve correct fields and correct any inaccurate values. No tools.",
                cases=cases,sequence=seq)


if __name__=="__main__":
    sample, assessment = panel()
    save(STUDY/"panel.json", sample)
    save(STUDY/"eligibility.json",assessment)
    save(STUDY/"pilot.json",build(sample))
    print(Counter(r["eligibility"] for r in assessment.values()))
    print(Counter((r["target"],r["error"]) for r in sample.values()))
