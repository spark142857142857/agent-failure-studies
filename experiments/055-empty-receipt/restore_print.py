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


if __name__=="__main__":
    register="--register" in sys.argv;spec=plan(register);path=HERE/"restore-print.json"
    if register:save(path,spec)
    else:
        assert spec==read(path)
        data=evaluate(spec,"restore-print");target=HERE/"evaluations/restore-print.json"
        if "--write" in sys.argv:save(target,data)
        else:assert read(target)==data
