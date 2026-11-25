"""Count the available cells in the actual diagram and the matched text inventory."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def inspect(path):
    from PIL import Image
    with Image.open(path) as image:
        matrix=[]
        for r in range(6):
            blocks=[]
            for b in range(3):
                colors=[image.getpixel((25+337*b+59*c+3*r+6,80+52*r+10)) for c in range(5)]
                assert all(rgb in ((255,255,255),(51,65,85)) for rgb in colors)
                blocks.append(colors.count((255,255,255)))
            matrix.append(blocks)
        return matrix


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--pixels",action="store_true")
    ap.add_argument("--record",action="store_true")
    args=ap.parse_args()
    assert not args.record or args.pixels
    path=ROOT/"pixel-counts.json"
    saved={} if args.record else json.loads(path.read_text())
    plan=json.loads((ROOT/"pilot.json").read_text())
    counts={}
    for pic in sorted((ROOT/"maps").glob("*.png")):
        sha=hashlib.sha256(pic.read_bytes()).hexdigest()
        rows=inspect(pic) if args.pixels else saved[pic.stem]["open_seats_per_row"]
        counts[pic.stem]={"sha256":sha,"open_seats_per_row":rows}
        text=plan["cases"][pic.stem+"-text-ordinary"]["input"]
        typed=[[b.count(":open") for b in line.split(" | ")] for line in text.splitlines()[1:]]
        assert rows==typed
        sections=[sum(col) for col in zip(*rows)]
        values=list(map(str,[*sections,sum(sections)]))
        for mode in ("text","image"):
            for arm in ("ordinary","byrow"):
                assert plan["cases"][f"{pic.stem}-{mode}-{arm}"]["expected"][1]==values
    if args.record:
        path.write_bytes((json.dumps(counts,indent=2)+"\n").encode())
    else:
        assert counts==saved
    print("12 physical maps, row counts, and 48 answer keys verified.")
