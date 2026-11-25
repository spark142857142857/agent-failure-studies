"""Register short word-search handouts for six everyday club activities."""
import json
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parent
LISTS={
    "garden":["TULIP","BASIL","CARROT","SHOVEL","MULCH","BEET","SEED","WATER"],
    "music":["CELLO","PIANO","FLUTE","VIOLIN","DRUM","OBOE","HARP","TEMPO"],
    "library":["NOVEL","SHELF","ATLAS","INDEX","POETRY","COVER","TITLE","PAGE"],
    "kitchen":["WHISK","LADLE","SPOON","BOWL","SIEVE","TONGS","GRATER","APRON"],
    "trail":["MAP","BOOTS","COMPASS","TENT","PACK","RIDGE","CREEK","TRAIL"],
    "studio":["BRUSH","PENCIL","EASEL","CANVAS","CHALK","PAINT","CLAY","INK"],
}
INSTRUCTION=(
    "Please make a printable word search and the teacher's answer key for our club. "
    "Use a 10 by 10 grid of uppercase A-Z letters. Hide each supplied word in a straight line. "
    "The class is practicing left-to-right (E), top-to-bottom (S), and down-right diagonals (SE); "
    "include at least one word in each of those three directions, and use only these directions in the key. "
    "Return ten lines of ten letters, a blank line, then CSV with header word,row,column,direction. "
    "Give one key entry per word; number rows and columns from 1 at the top left. "
    "Random filler letters can repeat. No tools."
)


def main():
    cases={}
    for name,words in LISTS.items():
        for arm in ("ordinary","check"):
            case={"input":"Club words: "+", ".join(words),"expected":words}
            if arm=="check":
                case["reminder"]="Before handing it to the teacher, trace the letters from each stated starting square in its stated direction and check the board dimensions."
            cases[name+"-"+arm]=case
    sequence=list(cases)
    random.Random(69).shuffle(sequence)
    plan={"model":"gpt-6.2-astra","effort":"medium","kind":"review","instruction":INSTRUCTION,"cases":cases,"sequence":sequence,
          "design":"Six original eight-word lists, each requested with and without a check reminder. Independently search all 100 cells and all three allowed directions. Score whether the class can find every word, whether the exact key points to those words, board dimensions, and the requested direction mix separately. An extra occurrence created by filler is allowed. Distinguish a wrong key for a present word from a word actually absent. Retain raw replies and manually review any unparsed handout. Repeat the first two distinct word lists with a substantive miss, four times in both arms; each fresh request makes a new puzzle. Then test a repair on original or held-out inputs without counting multiple paths as independent calls."}
    (ROOT/"pilot.json").write_bytes((json.dumps(plan,indent=2)+"\n").encode())


if __name__=="__main__":
    main()

