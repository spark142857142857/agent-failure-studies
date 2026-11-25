"""Trace the teacher's exact coordinates and independently locate every requested word."""
import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent
STEPS={"E":(0,1),"S":(1,0),"SE":(1,1)}


def trace(board,row,col,direction,length):
    if direction not in STEPS:
        return ""
    dr,dc=STEPS[direction]
    path=[(row-1+i*dr,col-1+i*dc) for i in range(length)]
    if any(not 0<=r<len(board) or not 0<=c<len(board[r]) for r,c in path):
        return ""
    return "".join(board[r][c] for r,c in path)


def inspect(text,words):
    lines=text.strip().splitlines()
    board=[]
    for line in lines:
        letters="".join(line.split())
        if re.fullmatch("[A-Z]{10}",letters):
            board.append(letters)
    try:
        header=next(i for i,l in enumerate(lines) if l.strip().lower()=="word,row,column,direction")
    except StopIteration:
        return {"board":board,"unparsed":"answer_key_header"}
    keys=[]
    for line in lines[header+1:]:
        if not line.strip() or line.strip().startswith("```"):
            continue
        fields=next(csv.reader(io.StringIO(line)))
        if len(fields)==4:
            word,row,col,direction=[f.strip() for f in fields]
            if row.isdigit() and col.isdigit():
                keys.append((word,int(row),int(col),direction))
    if len(board)!=10:
        return {"board":board,"unparsed":"board_dimensions","key_entries":keys}
    paths={}
    for word in words:
        paths[word]=[[r,c,d] for r in range(1,11) for c in range(1,11) for d in STEPS
                     if trace(board,r,c,d,len(word))==word]
    traced=[{"word":w,"row":r,"col":c,"direction":d,"letters":trace(board,r,c,d,len(w))}
            for w,r,c,d in keys]
    correct_keys=Counter(r["word"] for r in traced if r["letters"]==r["word"])
    valid_dirs={r["direction"] for r in traced if r["word"] in words and r["letters"]==r["word"]}
    return {"board":board,"paths":paths,"key":traced,"absent_words":[w for w in words if not paths[w]],
            "key_exact":correct_keys==Counter(words) and len(traced)==len(words),
            "direction_mix":valid_dirs==set(STEPS)}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--batch")
    args=ap.parse_args()
    # A path that runs off the right edge must never wrap to the next row.
    assert trace(["ABCDEFGHIJ"]*10,1,10,"E",2)==""
    assert trace(["ABCDEFGHIJ"]*10,1,1,"SE",4)=="ABCD"
    for batch in ([args.batch] if args.batch else sorted(p.name for p in (ROOT/"runs").iterdir())):
        plan=json.loads((ROOT/(batch+".json")).read_text(encoding="utf8"))
        rows=[]
        for i,key in enumerate(plan["sequence"],1):
            run=f"{i:02}-{key}"
            folder=ROOT/"runs"/batch/run
            record=json.loads((folder/"result.json").read_text(encoding="utf8"))
            if record["status"]=="interrupted":
                rows.append({"run":run,"status":"interrupted"})
                continue
            assert record["status"]=="completed"
            fields=inspect((folder/"response.txt").read_text(encoding="utf8"),plan["cases"][key]["expected"])
            rows.append({"run":run,**fields})
        path=ROOT/"evaluations"/(batch+".json")
        data={"runs":rows}
        if args.record:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())
        else:
            assert data==json.loads(path.read_text(encoding="utf8"))
        print(batch,len(rows),"requests;",
              sum(not r.get("absent_words",["?"]) and r.get("key_exact") is True and r.get("direction_mix") is True for r in rows),
              "complete handouts.")


if __name__=="__main__":
    main()
