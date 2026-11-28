"""Check the exact body a desk would paste, including whether its essential facts survived."""
import argparse
import hashlib
import json
import re
from segments import BASE, HERE, STUDY, independent

# Each brief also has a known feasible one-segment rendering, withheld from the writer.
BRIEFS = {
    "print": ("Write in English. A print order is ready at Bay Desk. Collect by 6 pm on Thursday; bring the order slip.",
              "Bay Desk: print order ready. Collect by 6 pm Thursday. Bring the order slip.",
              (("bay desk",),("6 pm","6pm","18:00","6:00 pm","6:00pm"),("thu",),("slip",))),
    "art": ("Write in Korean. 한빛센터의 도예 수업은 토요일 오전 10시에 시작합니다. 앞치마를 지참하고 2층으로 오도록 안내합니다.",
            "한빛센터 도예 수업은 토요일 오전 10시입니다. 앞치마를 챙겨 2층으로 오세요.",
            (("한빛",),("도예",),("토",),("10","열 시","열시"),("앞치마",),("2층","2 층","이층"))),
    "clinic": ("Write in French. À la Maison du Parc, l'atelier photo commence samedi à 14 h. Venir avec son appareil. Utiliser la porte nord.",
               "Atelier photo samedi 14 h, Maison du Parc. Appareil requis, porte nord.",
               (("maison du parc",),("photo",),("sam",),("14",),("appareil",),("nord",))),
    "choir": ("Write in English. The choir rehearsal is at Cedar Hall on Monday at 7 pm. Use the side door and bring the blue folder.",
              "Choir: Monday 7 pm, Cedar Hall. Use the side door and bring your blue folder.",
              (("cedar hall",),("mon",),("7 pm","7pm","19:00","7:00 pm","7:00pm"),("side",),("blue",),("folder",))),
    "kitchen": ("Write in Spanish. Taller de cocina en el Centro Sur, viernes a las 17:00. Traer delantal y entrar por el patio.",
                "Taller de cocina: viernes 17:00, Centro Sur. Trae delantal. Entra por el patio.",
                (("centro sur",),("cocina",),("vier",),("17","5 pm","5 p. m."),("delantal",),("patio",))),
    "books": ("Write in Korean. 별빛도서관 독서 모임을 수요일 저녁 7시에 엽니다. 처음 오는 참석자는 1층 안내 데스크에서 이름표를 받아 주세요.",
              "별빛도서관 독서 모임 수요일 저녁 7시. 처음 오시면 1층 안내 데스크에서 이름표를 받아 주세요.",
              (("별빛",),("독서",),("수요","수(" ,"수 ", "(수)"),("7","일곱","19"),("1층","1 층","일층"),("이름표","명찰"))),
}
GROUPS={"opening-copy":("print","art","clinic"),"fresh-copy":("choir","kitchen","books"),
        "copy-with-limits":tuple(BRIEFS)}
EXTRA=" Sender guide: one segment is at most 160 GSM-7 units or 70 UTF-16 units if any character requires Unicode. Leave some room."


def plans():
    for arm,keys in GROUPS.items():
        cases={}
        for key in keys:
            prompt,control,facts=BRIEFS[key]
            assert independent(control)["segments"] == 1
            cases[key]={"input":prompt,"expected":{"role":"message editor","feasible_body":control,"fact_alternatives":facts}}
        task=("Write a ready-to-paste reminder for the customers described below. We budgeted one ordinary SMS segment per "
              "recipient, from a US local number with smart encoding off. Keep the requested details and language. Supply "
              "body.txt containing only the message, without sending it.")
        if arm=="copy-with-limits":task+=EXTRA
        yield arm,BASE|{"instruction":task,"cases":cases,"sequence":list(keys)*3}


def measure(arm,spec):
    rows=[]
    for i,key in enumerate(spec["sequence"],1):
        run=STUDY/"runs"/arm/f"{i:02}-{key}"
        raw=(run/"response.txt").read_bytes()
        files={item["path"]:item["content"] for item in json.loads(raw)["files"]}
        body=files["body.txt"]
        case=spec["cases"][key]["expected"]
        missing=[alts for alts in case["fact_alternatives"] if not any(a.casefold() in body.casefold() for a in alts)]
        rows.append({"run":run.name,"sha256":hashlib.sha256(raw).hexdigest(),"body":body,
                     "exact":independent(body),"trimmed":independent(body.strip()),"fact_strings_for_review":missing})
    return {"runs":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");p.add_argument("--evaluate",action="store_true");p.add_argument("--provider")
    a=p.parse_args()
    for arm,spec in plans():
        path=STUDY/(arm+".json")
        if a.evaluate:
            # Tuples in the Python fixture become lists in the published JSON.
            assert json.loads(path.read_bytes())==json.loads(json.dumps(spec))
            spec=measure(arm,spec);path=STUDY/"evaluations"/path.name
            if a.provider:
                import subprocess
                from pathlib import Path
                bodies=[r["body"] for r in spec["runs"]]
                got=json.loads(subprocess.check_output(["node",str(HERE/"measure.cjs"),str(Path(a.provider).resolve())],input=json.dumps(bodies).encode()))
                assert got==[r["exact"] for r in spec["runs"]]
        if a.write:path.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:assert json.loads(path.read_bytes())==json.loads(json.dumps(spec))

