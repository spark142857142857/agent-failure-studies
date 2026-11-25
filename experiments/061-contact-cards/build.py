"""Register address book cards with two distinct postal addresses."""
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CONTACTS=[
    ("Mira","Vale","North Quay","Birch","Unit 4","Bayview"),
    ("Jules","Park","Paper Shed","Elm","Suite 2","Aster"),
    ("Ari","Rosen","Field House","Maple","Floor 3","Brook"),
    ("Noa","River","Cedar Works","Alder","Room 6","Lark"),
    ("Ren","Chen","Print Club","Ash","Unit 7","Reed"),
    ("Lina","Moss","West Annex","Willow","Studio 5","Dale"),
]
INSTRUCTION=(
    "Make one vCard 3.0 file I can import into my address book from the form below. "
    "Keep the supplied display name, family and given name, both labelled postal addresses, "
    "and the full contact note. The work and home address fields should still be separately editable after import. "
    "Each address has fields for PO box, extended address, street, city, region, postal code and country, "
    "in that order. Preserve the form's exact field text. Return the file contents. No tools."
)


def main():
    cases={}
    for i,(given,family,place,street,unit,city) in enumerate(CONTACTS):
        for variant in ("plain","punctuation"):
            work=["",unit,f"{12+i} {street} Road",city,"WA",f"00{240+i}","US"]
            home=["","",f"{80+i} {street} Lane",city,"WA",f"00{340+i}","US"]
            note=f"Use {place} for deliveries."
            if variant=="punctuation":
                work[2]+=f", {place}"
                home[1]=f"Rear; {unit}"
                note=f"Deliver to {place}, weekdays only.\nAt reception ask for {given}; wait for the call."
            source={"family":family,"given":given,"display":given+" "+family,"work":work,"home":home,"note":note}
            for arm in ("ordinary","import"):
                key=f"form{i+1:02}-{variant}-{arm}"
                cases[key]={"input":json.dumps(source,ensure_ascii=False,indent=2),"expected":source}
                if arm=="import":
                    cases[key]["reminder"]="Check how separators and line breaks will import. Keep punctuation that belongs inside a field and retain each address label."
    sequence=list(cases)
    random.Random(61).shuffle(sequence)
    plan={"model":"gpt-6.2-astra","effort":"medium","instruction":INSTRUCTION,"kind":"review","cases":cases,"sequence":sequence,
          "design":"Six fictional people; compare a plain form with its punctuation/multiline variant and cross with an import reminder. Read the actual .vcf payload with Python vobject 0.9.9. Score raw and single-fence contents, card count, FN/N, the seven labelled work/home components including leading postal zeroes, and the literal note separately. Extract no missing components by inference. Repeat the first two different forms with a changed imported field four times per matched condition. Reject a grading key if a known-correct file does not import as expected. This is one local parser, not a phone-sync test.",
          "source":"https://www.rfc-editor.org/rfc/rfc2426#section-3.2.1"}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2,ensure_ascii=False)+"\n").encode())


if __name__=="__main__":
    main()

