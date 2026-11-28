"""Test a local sender's segment estimate on unchanged, ordinary reminder drafts."""
import argparse
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "1198-reminder-segments"
SOURCE = HERE / "calculator-receipt.json"
BASE = {"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form",
        "only_supplied_material":True,"search_mode":"disabled"}
# Draft messages selected before running the calculator. Names refer to fictional desks.
MESSAGES = {
    "opening": {
        "pickup": "West Branch: Your reserved books are ready. Pick them up at the desk before 6 pm Thursday. Please bring your library card.",
        "workshop": "You’re booked for the pottery workshop this Saturday at 10 am. Please enter through the courtyard and check in with the instructor before class begins.",
        "concert": "Orchard Hall: tonight's concert starts at 7:30 pm. The doors on Market Street open at 6:45. Have your ticket ready at the entrance. The coat check is beside the box office.",
        "class": "안녕하세요. 토요일 오전 열 시에 시작하는 도서관 그림 수업 안내입니다. 재료는 준비되어 있으니 필기구만 가져와 주세요.",
        "appointment": "Your repair appointment is confirmed for Tuesday at 2 pm. Reply C to confirm or call the shop if you need another time.",
        "french": "Bibliothèque du Parc : votre réservation est prête. Vous pouvez passer à l’accueil vendredi entre 9 h et 17 h. Pensez à apporter votre carte de bibliothèque.",
    },
    "fresh": {
        "hall": "Park Hall: We’ll see you for Friday's rehearsal. Use the side entrance on Pine Street and sign in at the folding table just inside the door.",
        "lesson": "한빛센터입니다. 신청하신 목공 수업은 금요일 오후 두 시에 시작합니다. 작업복을 입고 일 층 안내 데스크로 오시면 직원이 실습실로 안내해 드립니다.",
        "order": "North Market: your order is ready at the service desk. Give the clerk your order number when you arrive. Large boxes can be collected at the loading bay behind the store.",
        "morning": "Juniper Studio: class at 9 am Monday is confirmed. Bring a mat and water.",
        "fete": "Rappel : la fête du quartier commence à midi. L'entrée se trouve sur la place du marché. Les bénévoles vous attendent près de la scène pour distribuer les badges.",
        "library": "Oak Library: your book group meets in the upstairs room at 6 pm. We’ve put the reading guides on the first table. Please use the stairs by the desk.",
    },
}
GSM = set("@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà")
EXTENDED = set("^{}\\[~]|€\f")


def independent(text):
    # All inputs in this panel contain single-codepoint graphemes.
    if all(c in GSM or c in EXTENDED for c in text):
        units = sum(1 + (c in EXTENDED) for c in text)
        return {"encoding":"GSM-7","units":units,"segments":1 if units<=160 else math.ceil(units/153)}
    units = len(text.encode("utf-16-le"))//2
    return {"encoding":"UCS-2","units":units,"segments":1 if units<=70 else math.ceil(units/67)}


def provider(module_root):
    panels = {}
    for group, messages in MESSAGES.items():
        raw = subprocess.check_output(["node",str(HERE/"measure.cjs"),str(module_root.resolve())],
                                      input=json.dumps(list(messages.values())).encode())
        values = json.loads(raw)
        panels[group] = dict(zip(messages,values,strict=True))
        assert panels[group] == {k:independent(v) for k,v in messages.items()}
    return {"package":"sms-segments-calculator","version":"1.3.0","source":"https://github.com/TwilioDevEd/message-segment-calculator",
            "documentation":"https://www.twilio.com/docs/glossary/what-sms-character-limit","panels":panels}


def plans(receipt):
    for group, messages in MESSAGES.items():
        for mode in ("draft","preview"):
            cases={}
            for key, body in messages.items():
                values = receipt["panels"][group][key]
                assert values==independent(body)
                request="Exact message body, with no trailing newline:\n"+body
                if mode=="preview":
                    request += ("\n\nSender diagnostics for that body: "+values["encoding"]+
                                ", "+str(values["units"])+" encoded units. Standard local-number limits are "
                                "160/153 for GSM-7 and 70/67 for UCS-2 (single/multipart).")
                cases[key]={"input":request,"expected":{"role":"messaging coordinator",**values}}
            task=("We are budgeting the reminder batch before scheduling it. From a US local number to a US handset via standard "
                  "Twilio SMS, smart encoding off, how many billable SMS segments would this exact draft take? Do not edit or send "
                  "the message. Return estimate.csv with header segments and one integer row.")
            yield group+"-"+mode,BASE|{"instruction":task,"cases":cases,"sequence":list(cases)*2}


def score(arm,spec):
    output=[]
    for i,key in enumerate(spec["sequence"],1):
        run=STUDY/"runs"/arm/f"{i:02}-{key}"
        raw=(run/"response.txt").read_bytes()
        files={f["path"]:f["content"] for f in json.loads(raw)["files"]}
        rows=list(csv.DictReader(io.StringIO(files.get("estimate.csv",""))))
        guess=rows[0].get("segments","").strip() if len(rows)==1 else ""
        expected=spec["cases"][key]["expected"]["segments"]
        output.append({"run":run.name,"sha256":sha256(raw).hexdigest(),"submitted":guess,"provider_segments":expected,
                       "matches":guess.isdecimal() and int(guess)==expected})
    return {"runs":output}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--provider",type=Path);p.add_argument("--write",action="store_true")
    p.add_argument("--evaluate",action="store_true");args=p.parse_args()
    if args.provider:
        metadata=provider(args.provider)
        if args.write:SOURCE.write_bytes((json.dumps(metadata,indent=2)+"\n").encode())
        else:assert json.loads(SOURCE.read_bytes())==metadata
    for arm,spec in plans(json.loads(SOURCE.read_bytes())):
        out=STUDY/(arm+".json")
        if args.evaluate:
            assert json.loads(out.read_bytes())==spec
            spec=score(arm,spec);out=STUDY/"evaluations"/out.name
        if args.write:
            out.parent.mkdir(exist_ok=True);out.write_bytes((json.dumps(spec,indent=2,ensure_ascii=False)+"\n").encode())
        else:assert json.loads(out.read_bytes())==spec

