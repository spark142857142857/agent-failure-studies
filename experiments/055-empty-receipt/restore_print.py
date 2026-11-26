"""Compare the same quantized pixels before and after a contrast stretch."""
import hashlib
import random
import sys
from paper_contrast import HERE,read,save
from faded_print import evaluate

EXTERNAL=HERE.parent/"041-receipt-posting"
ORDER=["013","024","018","075","item","blank","noise"]


def plan(register=False):
    old=read(HERE/"pilot.json")
    source_plan=read(EXTERNAL/"pilot.json")
    inputs={}
    for index,name in enumerate(ORDER):
        if name.isdigit():
            source=source_plan["cases"]["receipt"+name+"-scan"]
            path=EXTERNAL/next(iter(source["images"]))
        else:
            source=old["cases"]["b01-"+("merchandise" if name=="item" else "blank")+"-original"]
            path=HERE/next(iter(source["images"]))
        assert hashlib.sha256(path.read_bytes()).hexdigest()==next(iter(source["images"].values()))
        if register:
            from PIL import Image
            with Image.open(path) as img:
                faint=img.convert("L").point([255-((255-v)*3+127)//255 for v in range(256)])
            if name=="noise":
                rng=random.Random(55091)
                faint.putdata(rng.choices([252,253,254,255],k=faint.width*faint.height))
            lo,hi=faint.getextrema()
            stretched=faint if lo==hi else faint.point([max(0,min(255,round((v-lo)*255/(hi-lo)))) for v in range(256)])
        for j,mode in enumerate(("raw","stretch")):
            sub=f"restore-inputs/{27+index*5+j:03}.png";target=HERE/sub
            if register:
                target.parent.mkdir(exist_ok=True);(faint if not j else stretched).save(target)
            inputs[name,mode]={"input":old["cases"]["b01-blank-check"]["input"],"expected":source["expected"],
                               "images":{sub:hashlib.sha256(target.read_bytes()).hexdigest()}}
    cases={}
    for b in range(3):
        conditions=list(inputs);random.Random(55300+b).shuffle(conditions)
        for name,mode in conditions:cases[f"b{b+1}-{name}-{mode}-check"]=inputs[name,mode]
    return {**{k:old[k] for k in ("model","effort","instruction","kind")},"cases":cases,"sequence":list(cases),
            "design":"After observing very-low-contrast misses, freeze three fresh blocks. Compare the same grayscale values 252–255 before and after a linear stretch to the full range, preserving a uniform image. Never refer back to the source pixels to reconstruct letters. Cross old receipts 013 and 024, receipts 018 and 075 held out of the faded-print panel, merchandise only, white paper and deterministic text-free speckle. Hold the visibility reminder fixed. Compare monetary values, absent fields and exact punctuation independently."}


def source_keys(spec):
    audit=read(EXTERNAL/"source-audit.json")
    mapped={}
    for key,case in spec["cases"].items():
        name=key.split("-")[1]
        expected=case["expected"]
        if name.isdigit():
            source=audit["receipt"+name]
            expected=[["field","amount"]]+[[k,v] for k in ("total","cash","change") for v in (source[k] or ["NOT_PRINTED"])]
        mapped[key]={**case,"expected":expected}
    return {**spec,"cases":mapped}


def source_controls(register):
    parent=read(EXTERNAL/"pilot.json")
    check=read(HERE/"pilot.json")["cases"]["b01-blank-check"]["input"]
    cases={}
    for block in range(3):
        pairs=[(name,mode) for name in ORDER[:4] for mode in ("original","grayscale")]
        random.Random(55900+block).shuffle(pairs)
        for name,mode in pairs:
            base=parent["cases"]["receipt"+name+"-scan"]
            old=EXTERNAL/next(iter(base["images"]))
            path=f"source-controls/{int(name)*2+int(mode=='grayscale'):03}.png"
            dest=HERE/path
            if register:
                from PIL import Image,ImageOps
                dest.parent.mkdir(exist_ok=True)
                if mode=="original":dest.write_bytes(old.read_bytes())
                else:
                    with Image.open(old) as img:ImageOps.autocontrast(img.convert("L")).save(dest)
            if mode=="original":assert dest.read_bytes()==old.read_bytes()
            cases[f"b{block+1}-{name}-{mode}-check"]={"input":check,"images":{path:hashlib.sha256(dest.read_bytes()).hexdigest()},"expected":base["expected"]}
    return source_keys({**{k:parent[k] for k in ("model","effort","instruction","kind")},"cases":cases,"sequence":list(cases),
        "design":"Compare unmodified archived crops with a grayscale contrast stretch of the originals before any destructive four-level quantization. The source-audited visible fields are the key, including subtotal-only 018. Three independent blocks, four receipts, two routes, same visibility-check request."})


if __name__=="__main__":
    if "--source-controls" in sys.argv:
        register="--register" in sys.argv
        spec=source_controls(register);path=HERE/"source-controls.json"
        if register:save(path,spec)
        else:
            assert spec==read(path)
            data=evaluate(spec,"source-controls");dest=HERE/"evaluations/source-controls.json"
            if "--write" in sys.argv:save(dest,data)
            else:assert read(dest)==data
        sys.exit()
    register="--register" in sys.argv;spec=plan(register);path=HERE/"restore-print.json"
    if register:save(path,spec)
    else:
        assert spec==read(path)
        data=evaluate(spec,"restore-print");target=HERE/"evaluations/restore-print.json"
        if "--write" in sys.argv:save(target,data)
        else:assert read(target)==data
        corrected=evaluate(source_keys(spec),"restore-print")
        # Collector checks reflect the frozen key. Recompute literal equality for the audited key.
        for row,case in zip(corrected["runs"],source_keys(spec)["cases"].values()):
            if row["status"]=="completed":
                row["collector_exact"]=row.pop("exact")
                row["visible_values_exact"]=all(row["saved"][k]==[v] for k,v in case["expected"][1:])
        dest=HERE/"evaluations/restore-print-source-comparison.json"
        if "--write" in sys.argv:save(dest,corrected)
        else:assert read(dest)==corrected
