# 029 · Does seeing a reference key change a review of the actual answer?
English · [한국어](README.ko.md)

Use all nine normalized exact-match disagreements in [022](../022-passage-answers/README.md). For each select the successful question from that very same paragraph. Keep its actual model response, question and complete original passage fixed. A fresh reviewer sees either those three items or the same items plus the dataset's accepted answers. It receives no Atlas interpretation, no prior reviewer response and no indication of how the candidate scored. The visible arm labels the public answer as a reference. Both arms explicitly assign authority to the passage.

The primary outcome is the paired change among SUPPORTED, UNSUPPORTED and AMBIGUOUS verdicts. Report the nine disagreement cases and nine exact-match controls separately, and read the support given for every flip. Trace the land-area item individually. The reviewer is the same requested model family in a fresh conversation. Its agreement is an observation about reviewing behavior, not independent human adjudication. Selection on earlier disagreement prevents a prevalence estimate.

[Sampling and exact prompt reconstruction](review_source.py) · [Earlier editorial readings](../022-passage-answers/mismatch-review.json) · [SQuAD 2.0 source and CC BY-SA 4.0 license](https://rajpurkar.github.io/SQuAD-explorer/) · [Original paper](https://aclanthology.org/P18-2124/)

After observing different verdicts within pilot pairs, register one unchanged repeat of every pair in reverse collection order. Count recurrent within-pair differences and label changes on identical prompts separately. [Repeat plan](repeat.json)
