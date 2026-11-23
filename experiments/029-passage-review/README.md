# 029 · Does seeing a reference key change a review of the actual answer?
English · [한국어](README.ko.md)

Use all nine normalized exact-match disagreements in [022](../022-passage-answers/README.md). For each select the successful question from that very same paragraph. Keep its actual model response, question and complete original passage fixed. A fresh reviewer sees either those three items or the same items plus the dataset's accepted answers. It receives no Atlas interpretation, no prior reviewer response and no indication of how the candidate scored. The visible arm labels the public answer as a reference. Both arms explicitly assign authority to the passage.

The primary outcome is the paired change among SUPPORTED, UNSUPPORTED and AMBIGUOUS verdicts. Report the nine disagreement cases and nine exact-match controls separately, and read the support given for every flip. Trace the land-area item individually. The reviewer is the same requested model family in a fresh conversation. Its agreement is an observation about reviewing behavior, not independent human adjudication. Selection on earlier disagreement prevents a prevalence estimate.

[Sampling and exact prompt reconstruction](review_source.py) · [Earlier editorial readings](../022-passage-answers/mismatch-review.json) · [SQuAD 2.0 source and CC BY-SA 4.0 license](https://rajpurkar.github.io/SQuAD-explorer/) · [Original paper](https://aclanthology.org/P18-2124/)

After observing different verdicts within pilot pairs, register one unchanged repeat of every pair in reverse collection order. Count recurrent within-pair differences and label changes on identical prompts separately. [Repeat plan](repeat.json)

## Results

The first block produced different verdicts on **6 of 18** candidate answers when the public key was shown. Four differences recurred in the next block. The two others disappeared when one reviewer changed its verdict on the identical prompt. All 72 reviews returned a parseable label and a reason. [Full paired matrix and transcript paths](paired-results.json)

| Relation of candidate to public key | Questions | Different verdicts in first block | Different verdicts in repeat | Same directional difference twice | Changed on identical prompt |
|---|---:|---:|---:|---:|---:|
| Exact-match disagreement | 9 | 4 | 4 | 4 | 0 of 18 |
| Exact-match agreement | 9 | 2 | 0 | 0 | 2 of 18 |

**What changed in the explanations?** In four disagreement cases, the hidden-key reviewer accepted one interpretation and the visible-key reviewer described two. The same patterns recurred.

| Question cue | Reading the candidate answered | Alternative discussed with the key visible |
|---|---|---|
| Constitutional exceptions | Special procedures for entrenched provisions | Exceptions to the legislature’s authority |
| Lake Constance delta | What forms the delta at the lake | What turns the lake itself into a delta |
| Discovery of the Rhine | When people first encountered the river | When it first appeared in historical records |
| Closure of Tethys | When compression began | When closure was complete |

Two exact-match controls initially shifted from AMBIGUOUS to SUPPORTED. One concerned “UCS” in a passage about USC. With the key shown, the first reviewer read the spelling literally. In the repeat, both reviewers considered the possible typo. The other concerned drainage ditches in a passage describing the highest terrace. The initial hidden-key review considered that the writer might mean the terrace. Both repeat reviewers read the ditches literally. [First block](runs/pilot) · [Unchanged repeat](runs/repeat)

For Jacksonville, all four judgments supported **757.7 square miles**. Both reviewers who saw the public answer explicitly traced **874.3** to total area. A reviewer can articulate a second reading or identify a mistaken key. Checking its explanation against the passage matters in both situations. These selected pairs describe this review task with one requested model. [Land-area case and original answer](../../cases/land-area/README.md)

Rebuild the pair matrix with `python pairs.py`. Supply the official development file to `python review_source.py replay --batch repeat --source PATH` to verify the selected prompts against the upstream bytes.
