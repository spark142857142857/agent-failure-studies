"""Rebuild registered pilots, exercise good and bad recipients, and replay native scores."""
import plistlib
import subprocess
import sys
import re
from design import BASE
from evaluate import full,studies,read
from recipient import outcome
from wide_intake import run as wide


SQL=[
"SELECT DISTINCT account FROM (SELECT account,sum(units) OVER(PARTITION BY account ORDER BY seq) AS b FROM T) WHERE b<0",
"SELECT DISTINCT a.account FROM T a JOIN T b ON a.account=b.account AND b.day=a.day+1 JOIN T c ON c.account=a.account AND c.day=a.day+2",
"SELECT account,label FROM T AS a WHERE seq=(SELECT max(seq) FROM T b WHERE b.account=a.account) AND label!='VOID'",
"SELECT seq,(SELECT min(seq) FROM T b WHERE b.account=a.account AND b.seq>a.seq AND b.label='SEND') FROM T a WHERE label='ASK'",
"WITH totals AS (SELECT account,sum(units) AS s FROM T GROUP BY account) SELECT account FROM totals WHERE s=(SELECT DISTINCT s FROM totals ORDER BY s DESC LIMIT 1 OFFSET 1)",
"SELECT first_day,count(*) FROM (SELECT min(day) AS first_day FROM T GROUP BY account) GROUP BY first_day",
"SELECT account,min(seq) FROM (SELECT *,sum(units) OVER(PARTITION BY account ORDER BY seq) AS s FROM T) WHERE s>=TARGET GROUP BY account",
"SELECT seq FROM (SELECT *,lag(label) OVER(PARTITION BY account ORDER BY seq) AS prev FROM T) WHERE prev=label",
"SELECT DISTINCT account FROM T WHERE label='BUY' EXCEPT SELECT account FROM T WHERE label='RETURN'",
"SELECT account,label FROM (SELECT *,row_number() OVER(PARTITION BY account ORDER BY day DESC,seq DESC) AS n FROM T WHERE day<=TARGET) WHERE n=1 AND label!='VOID'",
]


def controls():
    for folder in studies()[:10]:
        plan=read(folder/"pilot.json")
        n=int(folder.name[:3])-151
        for key,case in plan["cases"].items():
            exp=case["expected"];i=int(key[4])-1
            sql=re.sub(r"\bT\b",exp["table"],SQL[n]).replace("TARGET",str(i+2))
            assert outcome("sql",sql,exp)["pass"],(n,key)
            assert not outcome("sql","SELECT 'unused result'",exp)["pass"]
    for reader,key,good,bad in [
        ("regex",{"tests":[["A1","1"],["A! ",None]]},r"A(?P<value>[0-9])","A."),
        ("merge",{"profiles":[{"a":1,"b":2}],"want":[{"b":2}]},'{"a":null}','{}'),
        ("pointer",{"doc":{"a/b":2},"tokens":["a/b"]},"/a~1b","/a/b"),
        ("tsv",{"rows":[["id","note"],["01","a\tb"]]},'id\tnote\n01\t"a\tb"','id\tnote\n01\ta\tb'),
        ("xml",{"ns":"urn:a","id":"1","title":"A & B"},'<label xmlns="urn:a" id="1"><title>A &amp; B</title></label>','<label id="1"><title>A &amp; B</title></label>'),
        ("anchor",{"text":"A <B>","href":"/a"},'<a href="/a">A &lt;B&gt;</a>','<a href="/a">A <B></a>'),
        ("form",{"pairs":[["q","A+B"],["x",""]]},"q=A%2BB&x=","q=A+B&x="),
        ("address",{"names":[["A, B","a@example.org"]]},'"A, B" <a@example.org>','A, B <a@example.org>'),
        ("jsonl",{"rows":[{"a":None},{}]},'{"a":null}\n{}','{}\n{}'),
        ("plist",{"value":{"code":"01"}},plistlib.dumps({"code":"01"}).decode(),plistlib.dumps({"code":1}).decode()),
        ("url",{"base":"https://example.org/p/","absolute":"https://example.org/p/A%23B"},"A%23B","A#B"),
        ("scalar",{"value":"12"},"12","21"),
        ("object",{"value":{"action":"KEEP","value":"01"}},'{"action":"KEEP","value":"01"}','{"action":"KEEP","value":1}'),
    ]:
        assert outcome(reader,good,key)["pass"] and not outcome(reader,bad,key)["pass"],reader


if __name__=="__main__":
    subprocess.run([sys.executable,BASE/"design.py","ledger","intake","deliveries","workshop","handoffs"],check=True)
    controls()
    full()
    assert wide()==read(BASE/"intake-stress.json")
    for script in ("052-handover-readers/setup_counts.py","055-empty-receipt/paper_contrast.py","055-empty-receipt/shade_names.py","055-empty-receipt/uniform_gate.py"):
        args=["verify"] if script.endswith("paper_contrast.py") else []
        subprocess.run([sys.executable,BASE.parent/script,*args],check=True)
