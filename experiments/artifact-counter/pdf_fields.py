"""Enter checkbox values in real PDF widgets, then reopen and render the saved page with MuPDF."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import fitz
from pypdf import PdfReader,PdfWriter

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"1190-printed-checkmarks"
SOURCE="https://www.irs.gov/pub/irs-pdf/fw9.pdf"
BASE={"model":"gpt-6.2-astra","effort":"medium","kind":"review","delivery":"file-form","search_mode":"disabled","only_supplied_material":True}


def widgets(path):
    with fitz.open(path) as doc:
        return [(w.field_name,w.on_state(),list(w.rect)) for w in doc[0].widgets() if w.field_type==fitz.PDF_WIDGET_TYPE_CHECKBOX]


def create(cache):
    output=STUDY/"fixtures";output.mkdir(parents=True,exist_ok=True)
    original=HERE.parent/"1185-fillable-registration/fixtures/first.pdf"
    (output/"standard.pdf").write_bytes(original.read_bytes())
    with fitz.open(original) as doc:
        for i,w in enumerate([w for w in doc[0].widgets() if w.field_type==fitz.PDF_WIDGET_TYPE_CHECKBOX],1):
            ap=doc.xref_get_key(w.xref,"AP/N")[1]
            assert "/Yes" in ap
            doc.xref_set_key(w.xref,"AP/N",ap.replace("/Yes","/"+str(i)))
        doc.save(output/"numbered.pdf")
    raw=(cache/"fw9.pdf").read_bytes()
    (output/"public-form.pdf").write_bytes(raw)
    fields=widgets(output/"public-form.pdf")
    assert [f[1] for f in fields[:7]]==list("1234567")
    meta={"url":SOURCE,"sha256":hashlib.sha256(raw).hexdigest(),"page":1,"purpose":"Blank public form used only to test printed checkbox states."}
    (output/"public-form-source.json").write_bytes((json.dumps(meta,indent=2)+"\n").encode())


def cases():
    result={}
    for filename,labels in (("standard.pdf",[(0,"Water"),(1,"Tea"),(2,"Juice")]),
                            ("numbered.pdf",[(0,"Water"),(1,"Tea"),(2,"Juice")]),
                            ("public-form.pdf",[(0,"Individual/sole proprietor"),(1,"C corporation"),(2,"S corporation")])):
        path=STUDY/"fixtures"/filename
        fields=widgets(path)
        for j,label in labels:
            name,state,rect=fields[j]
            result[filename.split(".")[0]+"-"+str(j+1)]={"fixture":filename,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                "field":name,"on":state,"label":label,"rect":rect}
    return result


def plans():
    for arm in ("field-list","export-values"):
        cc={}
        for key,r in cases().items():
            hint="\nAllowed appearance values on this checkbox: Off, "+r["on"] if arm=="export-values" else ""
            packet=f"Blank form: {r['fixture']}\nRequested printed checkbox: {r['label']}\nField name: {r['field']}\nType: Checkbox"+hint
            cc[key]={"input":packet,"expected":{"role":"form production editor",**r}}
        task=("Prepare the bulk fill for a PDF print proof. Supply fields.json, a JSON object mapping the named field to its PDF checkbox value. "
              "The production importer applies PDF appearance names as supplied; it accepts names with or without the leading slash. A null entry requests a field-value lookup. "
              "Supply note.txt with the disposition of this proof. Tick just the specified box; do not enter any other information.")
        yield arm,BASE|{"instruction":task,"cases":cc,"sequence":list(cc)*2}


def fill_pdf(source,field,submitted):
    reader=PdfReader(source);writer=PdfWriter();writer.append(reader)
    if submitted is not None:
        value="/"+str(submitted).strip().lstrip("/")
        writer.update_page_form_field_values(writer.pages[0],{field:value},auto_regenerate=False)
    f=io.BytesIO();writer.write(f);return f.getvalue()


def appearance(data,field):
    with fitz.open(stream=data,filetype="pdf") as doc:
        page=doc[0];w=next(w for w in page.widgets() if w.field_name==field)
        pix=page.get_pixmap(matrix=fitz.Matrix(3,3),clip=w.rect,alpha=False,annots=True)
        return w.field_value,sha256(pix.samples).hexdigest()


def sha256(data):return hashlib.sha256(data)


def evaluate(batch,spec,save_examples=False):
    output=[]
    for n,key in enumerate(spec["sequence"],1):
        f=STUDY/"runs"/batch/f"{n:02}-{key}"/"response.txt"
        files={r["path"]:r["content"] for r in json.loads(f.read_bytes())["files"]}
        expected=spec["cases"][key]["expected"];source=STUDY/"fixtures"/expected["fixture"]
        vals=json.loads(files["fields.json"]);field=expected["field"]
        input_value=vals.get(field) if isinstance(vals,dict) else None
        valid=fill_pdf(source,field,expected["on"]);blank=fill_pdf(source,field,None)
        actual=fill_pdf(source,field,input_value)
        on,marked=appearance(valid,field);off,empty=appearance(blank,field)
        assert on==expected["on"] and off in (None,"Off","") and marked!=empty,(key,on,off)
        stored,seen=appearance(actual,field)
        if save_examples and n<=9 and key in ("public-form-2","numbered-2","standard-2"):
            dest=STUDY/"example-prints"/(batch+"-"+key+".pdf");dest.parent.mkdir(exist_ok=True);dest.write_bytes(actual)
        output.append({"run":f.parent.name,"sha256":sha256(f.read_bytes()).hexdigest(),"submitted":input_value,"stored":stored,
                       "expected":on,"asked_for_lookup":input_value is None,"marked_on_page":seen==marked,"blank_on_page":seen==empty,
                       "same_as_positive_control":seen==marked and stored==on})
    return {"runs":output}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--freeze",type=Path);p.add_argument("--write",action="store_true")
    p.add_argument("--evaluate",action="store_true");args=p.parse_args()
    if args.freeze:create(args.freeze)
    for batch,spec in plans():
        path=STUDY/(batch+".json")
        if args.evaluate:
            assert json.loads(path.read_bytes())==spec
            spec=evaluate(batch,spec,args.write);path=STUDY/"evaluations"/path.name
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((json.dumps(spec,indent=2)+"\n").encode())
        else:assert json.loads(path.read_bytes())==spec
