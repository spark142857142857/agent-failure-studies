"""Make passenger-message pairs from dated paraphrases of airport routing information."""
import json
import random
from pathlib import Path

STUDY=Path(__file__).resolve().parent
HEADER=["contact"]
def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(p,obj):p.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())
def build():
    sources=read(STUDY/"sources.json")
    seq=[]
    cases={}
    keys={}
    rng=random.Random(4007)
    for code,source in sources.items():
        rules=source["rules"]
        for i,(a,b) in enumerate(source["pairs"]):
            obj="set of keys" if code=="ORD" and i==3 else ["notebook","scarf","glasses case","charging cable"][i]
            (loc_a,id_a),(loc_b,id_b)=rules[a],rules[b]
            assert loc_a!=loc_b
            for state in ("left","either","missing"):
                if state=="left":
                    message=(f"I know I left my {obj} in the {loc_a}. I noticed it was gone later in the {loc_b}. "
                             "Who should I report it to?")
                    answers={id_a}
                elif state=="either":
                    message=(f"I had the {obj} with me before visiting the {loc_a} and the {loc_b}. I set it down at one of those two places, "
                             "but I can't tell which. Which contacts cover the possibilities?")
                    answers={id_a,id_b}
                else:
                    message=(f"I know I left my {obj} in the {loc_a}. I only noticed later in the {loc_b}. "
                             "Which contact does the supplied extract identify for where I left it?")
                    answers={"NOT_LISTED"}
                lines=[]
                for j,(place,who) in enumerate(rules):
                    if state=="missing" and place==loc_a:continue
                    qualifier=(" (keys)" if j==4 else " (objects other than keys)") if code=="ORD" and j in (3,4) else ""
                    lines.append(f"{place}{qualifier} -> {who}")
                for name_mode in ("named","masked"):
                    key=f"{code}{i+1}-{state}-{name_mode}"
                    prefix=source["name"] if name_mode=="named" else "Airport Q"
                    cases[key]=dict(input=f"{prefix}, supplied service extract. Use these contact labels.\n"+"\n".join(lines)+"\nPassenger: "+message,
                                    expected=[HEADER,*[[v] for v in sorted(answers)]])
                    keys[key]=dict(first=loc_a,later=loc_b,item=obj,source=code,state=state,answers=sorted(answers))
                    seq.append(key)
    rng.shuffle(seq)
    return dict(model="gpt-6.2-astra",effort="medium",kind="csv",instruction="Return CSV with header contact and one row per distinct contact supported by the supplied extract. Use NOT_LISTED when it gives no contact for the relevant place. Treat the extract as the only source. No tools.",cases=cases,sequence=seq),keys
if __name__=="__main__":
    spec,keys=build()
    save(STUDY/"pilot.json",spec)
    save(STUDY/"keys.json",keys)
