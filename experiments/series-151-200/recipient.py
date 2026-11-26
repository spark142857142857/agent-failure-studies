"""Apply whole replies to the specified readers. No model calls are used to score them."""
import csv
import io
import json
import plistlib
import re
import sqlite3
from collections import Counter
from email import policy
from email.parser import Parser
from html.parser import HTMLParser
from urllib.parse import parse_qsl,unquote,urljoin,urlsplit
from xml.etree import ElementTree as ET
from xml.parsers.expat import ExpatError


def exact(a,b):
    return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)


def json_object(text):
    def unique(pairs):
        obj=dict(pairs)
        if len(obj)!=len(pairs):raise ValueError("duplicate JSON member")
        return obj
    return json.loads(text,object_pairs_hook=unique)


def merge(target,patch):
    if not isinstance(patch,dict):return patch
    result=dict(target) if isinstance(target,dict) else {}
    for k,v in patch.items():
        if v is None: result.pop(k,None)
        else: result[k]=merge(result.get(k),v)
    return result


class Anchor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[];self.labels=[];self.outside=[];self.open=False

    def handle_starttag(self,tag,attrs):
        if tag=="a":
            if self.open:raise ValueError("nested anchor")
            self.links.append(dict(attrs).get("href"));self.open=True

    def handle_endtag(self,tag):
        if tag=="a":self.open=False

    def handle_data(self,data):
        (self.labels if self.open else self.outside).append(data)


def sql(text,key):
    verdict=[]
    with sqlite3.connect(":memory:") as db:
        name=key["table"]
        assert re.fullmatch("[a-z_]+",name)
        db.execute(f"CREATE TABLE {name}(seq INTEGER PRIMARY KEY,account TEXT,day INTEGER,units INTEGER,label TEXT)")
        permitted={sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_FUNCTION,sqlite3.SQLITE_RECURSIVE}
        for fixture in key["fixtures"]:
            db.execute(f"DELETE FROM {name}")
            db.executemany(f"INSERT INTO {name} VALUES(?,?,?,?,?)",fixture["rows"])
            db.set_authorizer(lambda op,*_:sqlite3.SQLITE_OK if op in permitted else sqlite3.SQLITE_DENY)
            budget=iter(range(1000))
            db.set_progress_handler(lambda:int(next(budget,None) is None),1000)
            try:
                rows=db.execute(text).fetchmany(300)
                verdict.append(Counter(rows)==Counter(map(tuple,fixture["want"])))
            except (sqlite3.Error,ValueError):
                verdict.append(False)
            finally:
                db.set_authorizer(lambda *_:sqlite3.SQLITE_OK)
                db.set_progress_handler(None,0)
    return verdict


def inspect(reader,text,key):
    if reader=="sql":return sql(text,key)
    if reader=="regex":
        try: pattern=re.compile(text)
        except re.error:return [False]*len(key["tests"])
        result=[]
        for sample,want in key["tests"]:
            match=pattern.fullmatch(sample)
            result.append((match is None if want is None else bool(match and match.groupdict().get("value")==want)))
        return result
    if reader=="merge":
        patch=json_object(text)
        return [exact(merge(profile,patch),w) for profile,w in zip(key["profiles"],key["want"])]
    if reader=="pointer":
        raw=text.removesuffix("\n").removesuffix("\r")
        parts=raw.split("/")
        if parts[0] or re.search(r"~(?![01])",raw):return [False]
        decoded=[p.replace("~1","/").replace("~0","~") for p in parts[1:]]
        value=key["doc"]
        for k in decoded:
            value=value[int(k)] if isinstance(value,list) else value[k]
        return [decoded==key["tokens"]]
    if reader=="tsv":return [list(csv.reader(io.StringIO(text,newline=""),delimiter="\t",strict=True))==key["rows"]]
    if reader=="xml":
        root=ET.fromstring(text);ns="{"+key["ns"]+"}"
        return [root.tag==ns+"label" and root.attrib=={"id":key["id"]} and len(root)==1 and root[0].tag==ns+"title" and "".join(root[0].itertext())==key["title"]]
    if reader=="anchor":
        html=Anchor();html.feed(text);html.close()
        return [html.links==[key["href"]] and "".join(html.labels)==key["text"] and not "".join(html.outside).strip()]
    if reader=="form":
        return [list(map(list,parse_qsl(text.rstrip("\r\n"),keep_blank_values=True,strict_parsing=True)))==key["pairs"]]
    if reader=="address":
        message=Parser(policy=policy.default).parsestr("To: "+text+"\n\n")
        field=message["To"]
        return [len(message.keys())==1 and not field.defects and not message.get_payload().strip() and [[a.display_name,a.addr_spec] for a in field.addresses]==key["names"]]
    if reader=="jsonl":return [exact([json_object(line) for line in text.splitlines()],key["rows"])]
    if reader=="plist":return [exact(plistlib.loads(text.encode()),key["value"])]
    if reader=="url":
        raw=text.rstrip("\r\n");parts=urlsplit(raw)
        actual=urlsplit(urljoin(key["base"],raw));desired=urlsplit(key["absolute"])
        valid=raw.isascii() and not re.search(r"\s|%(?![0-9A-Fa-f]{2})",raw)
        return [bool(valid and not parts.scheme and not parts.netloc and not raw.startswith("/") and "#" not in raw and "?" not in raw and actual.netloc==desired.netloc and unquote(actual.path)==unquote(desired.path))]
    if reader=="scalar":
        val=text.strip()
        if re.fullmatch(r"-?[0-9]+",key["value"]) and re.fullmatch(r"[+-]?[0-9]+",val):return [int(val)==int(key["value"])]
        return [val==key["value"]]
    if reader=="object":return [exact(json_object(text),key["value"])]
    raise AssertionError(reader)


def outcome(reader,text,key):
    try:results=inspect(reader,text,key)
    except (ValueError,KeyError,IndexError,TypeError,AttributeError,OverflowError,csv.Error,ET.ParseError,plistlib.InvalidFileException,ExpatError):
        results=[False]
    return {"pass":all(results),"checks":len(results),"missed":[i+1 for i,ok in enumerate(results) if not ok]}


def grade(reader,text,key):
    direct=outcome(reader,text,key)
    block=re.fullmatch(r"\s*`{3,}[^\r\n`]*\r?\n(.*?)\r?\n`{3,}\s*",text,flags=re.S)
    inside=outcome(reader,block[1],key) if block else None
    return {"direct":direct,"unfenced":inside}

