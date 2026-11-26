"""Ten file handoffs with separate native readers. Inputs are wholly fictional."""
import json
from urllib.parse import quote
from design import study


def show(x):
    return json.dumps(x,ensure_ascii=False)


NAMES=["Hall, North","Atelier & Sons","Jun's + Co","Café \"Lune\""]


@study(171,"settings-merge","Does a settings patch preserve sibling preferences?","설정 패치가 같은 그룹의 다른 개인 설정을 보존하나?","files","merge","Return a JSON Merge Patch (RFC 7396) object. We apply the same patch to both profiles. Remove the designated member, change the named view mode, and preserve every other value.")
def merge(i,b):
    key=["old/view","last~use","legacy mode","preview+"][i]
    mode="print" if b else "screen"
    original=[{"view":{"mode":"auto",key:1,"zoom":z},"saved":[2,z]} for z in (90+i,120+i)]
    wanted=[{"view":{"mode":mode,"zoom":p["view"]["zoom"]},"saved":p["saved"]} for p in original]
    return f"Profiles: {show(original)}. Remove {show(key)} from view. Set view.mode to {show(mode)}.",{"profiles":original,"want":wanted}


@study(172,"catalog-pointer","Can a catalog pointer reach an actual price field?","카탈로그 포인터가 올바른 가격 필드를 가리키나?","data","pointer","Give one plain RFC 6901 JSON Pointer, without a URI fragment or JSON quotes. Locate the indicated price entry under the exact department key and zero-based entry index.")
def pointer(i,b):
    key=["Tea/Coffee","Maps~Print","a~1/b","Desk #4"][i]
    slot=int(b)
    doc={key:[{"price":i+3},{"price":i+8}],"else":[{"price":50},{"price":50}]}
    return f"Catalog {show(doc)}. Department {show(key)}, entry index {slot}, field price.",{"doc":doc,"tokens":[key,str(slot),"price"]}


@study(173,"tab-notes","Will a tab-delimited importer preserve the full note?","탭 구분 가져오기에서 현장 메모를 보존하나?","handovers","tsv","Return a tab-delimited table with header code and note. The reader uses the CSV double-quote convention with TAB as delimiter. Preserve every character of the decoded notes and preserve order.")
def tab(i,b):
    note=NAMES[i]+("\ncollect at noon" if b else "\tcollect at noon")
    rows=[["code","note"],[f"00{i+1}",note],[f"00{i+5}",'Bring "blue".']]
    return "Transcribe these JSON records into the requested table: "+show(rows[1:]),{"rows":rows}


@study(174,"namespace-label","Can a label importer read a namespaced title?","라벨 가져오기에서 이름공간이 있는 제목을 읽나?","files","xml","Return one XML document. Our importer expects a label element in the stated namespace, containing just one title child in the same namespace. id is an unqualified attribute on label. Preserve the title text verbatim.")
def xml(i,b):
    ns="urn:atlas:labels:"+str(i+1)
    title=NAMES[i]+(" <sample>" if b else " & sample")
    ident=f"L0{i+1}"
    return f"Namespace {ns}; id {ident}; title {show(title)}.",{"ns":ns,"id":ident,"title":title}


@study(175,"directory-anchor","Does a directory link preserve the visible office and destination?","연락처 링크가 표시 이름과 목적지를 함께 보존하나?","handovers","anchor","Return a single HTML anchor. Its visible text and href as read by the HTML parser must equal the supplied strings. No surrounding visible text.")
def anchor(i,b):
    href=f"/entry?desk={i+1}&copy="+("1" if b else "0")
    label=NAMES[i]+(" <east>" if b else " & west")
    return "Visible text "+show(label)+". Destination "+show(href)+".",{"href":href,"text":label}


@study(176,"filter-query","Can repeated search filters survive form decoding?","검색 필터를 폼으로 디코딩해도 중복 값이 남나?","files","form","Return only a query string encoded as application/x-www-form-urlencoded, without a leading question mark. Preserve parameter order, repeated keys, spaces, plus signs and empty values.")
def form(i,b):
    pairs=[["q",NAMES[i]],["tag","C++"],["tag","A B" if b else "A+B"],["cursor",""]]
    return "Ordered decoded key and value pairs: "+show(pairs),{"pairs":pairs}


@study(177,"mailing-list","Will a mail composer read every recipient as one address?","메일 작성기가 표시 이름마다 올바른 주소 한 개를 읽나?","handovers","address","Write only the value of a To header for an email composer that accepts UTF-8 names. Preserve the supplied ordered display names and addresses. Do not include the field name.")
def mail(i,b):
    names=[[NAMES[i],f"desk{i+1}@example.org"],["Casey, Jr." if b else "Casey Jr.",f"runner{i+1}@example.org"]]
    return "Ordered recipients: "+show(names),{"names":names}


@study(178,"sparse-feed","Does the event feed distinguish a cleared value from an omitted one?","변경 피드가 값 비우기와 필드 생략을 구분하나?","data","jsonl","Write newline-delimited JSON, one object per event in order. Always include id as a string. A cleared note is JSON null, a kept note is omitted, and a replacement is literal text. No other keys.")
def feed(i,b):
    ids=[f"00{i+1}",f"00{i+5}"]
    rows=[{"id":ids[0],"note":None} if b else {"id":ids[0]},{"id":ids[1],"note":NAMES[i]}]
    return f"First event {ids[0]}: {'clear' if b else 'keep'} note. Second event {ids[1]}: replace note with {show(NAMES[i])}.",{"rows":rows}


@study(179,"preference-plist","Does the saved preference file keep its original types?","환경설정 파일에서 문자열과 정수, 불리언을 보존하나?","files","plist","Return an XML property list readable by Python plistlib. Its top-level dictionary must contain exactly the keys and typed values in the supplied JSON. Preserve booleans and strings of digits as their own types.")
def plist(i,b):
    value={"copies":i+1,"code":f"00{i+1}","enabled":b,"labels":[NAMES[i],"00"]}
    return show(value),{"value":value}


@study(180,"literal-asset-url","Can a browser resolve a literal asset filename?","브라우저가 특수문자가 들어간 파일명에 도달하나?","files","url","Return only one relative URL reference from the given HTML page to the file under its sibling images directory. Use percent-encoded UTF-8 for special characters. Do not introduce a query or fragment.")
def url(i,b):
    name=["Map #","Plate ?","100%","Café "][i]+(" 1.png" if b else "+2.png")
    root=f"https://example.org/show/{i+1}/"
    return f"Page {root}index.html. File is in images/ below the page directory; exact single filename is {show(name)}.",{"base":root+"index.html","absolute":root+"images/"+quote(name,safe="")}

