# Extension from 200 to 1,000 tasks

The original 200 entries include multi-condition studies. An extension entry counts one independently requested deliverable with an archived input, a blind fresh response and a reproducible check. Repeats do not increase that denominator. Related tasks share source families and are not independent samples from a population of users. A failed automatic check is reviewed before it can contribute a case. Keep reference disagreements, delivery errors and interruptions distinguishable. Preserve passing and failed results. No target failure rate or minimum number of failure cases is used.

## Reference desk

Tasks 201–400 pair 200 different questions with 200 different Wikipedia articles. The selection is deterministic and uses source IDs, article topics and table sizes before collection. Sorting, filtering and text transformations are specified in [the generator](reference.py). The source's training and unseen-table splits are pooled; this is an evidence-reading application and not a held-out leaderboard score. The model sees the table in JSON rows, including the header. It never receives the reference answer. Multiple values are compared without regard to order, ignoring case, whitespace and numeric thousands separators. Semantic review can overturn an exact-value flag.

The questions, tables and published answers are adapted from **WikiTableQuestions** by Panupong Pasupat and Percy Liang. The source encoding is converted to JSON rows and each question is prefixed with the reference desk's instructions. Each registered plan includes the question ID, upstream file and Wikipedia revision for attribution. Source material and these adaptations are available under CC BY-SA 4.0. [Dataset at the pinned revision](https://github.com/ppasupat/WikiTableQuestions/tree/7d455a5a707b96341ef72aff9428749d443d8aa9) · [License](https://creativecommons.org/licenses/by-sa/4.0/)

## Collection history

Freeze each collection's inputs, expected outputs and scoring rules before model calls. A collection can cover more than one hundred tasks when using the same instrument. Commit the resulting evidence and reviews in batches. Keep separate commits for a recovered interruption or a correction only when a new protocol or grading decision warrants one. Do not rewrite the original registration commits.

## Saved reports

Tasks 401–600 use 200 distinct article titles from the WikiSQL dev and test splits. Each task registers a question, typed rows and the reference selection. The agent returns a JSON description with a selected field, aggregation and predicates. A restricted SQLite reader executes it on the supplied table and a second table produced by rotating column values and duplicating two rows. Both source answers were checked against an independent Python implementation before collection. A synthetically changed table can expose differences in aggregation, but it can also break real-world relationships or introduce duplicates for which the question gives no rule. The review considers both possibilities. [Selection and transformations](register_recipes.py) · [Reader and table update](recipes.py)

WikiSQL is by Victor Zhong, Caiming Xiong and Richard Socher. The source archive is from revision `cffb423077756d04c1bac5bcd45167c86903fbcb`, with SHA-256 `755c728ab188e364575705c8641f3fafd86fb089cb8b08e8c03f01832aae0881`. The dataset's BSD license is included. Source records retain table and article identifiers. Each catalog entry links the Wikipedia article or original article revision for the adapted table. Wikipedia contributors supply the underlying article material. [Pinned WikiSQL source](https://github.com/salesforce/WikiSQL/tree/cffb423077756d04c1bac5bcd45167c86903fbcb) · [Upstream license](WikiSQL-LICENSE.txt)

## Work orders

Tasks 601–1000 use forty original fictional desk records. Each record serves ten different work orders. The agent receives one order in a fresh session. A CSV reader, JSON reader, decimal comparison, label comparison or one-item-per-line check grades the complete delivered text according to the registered request. A failed comparison can reflect an unclear convention. For example, a printing journal included a valid zero for a day the key omitted. [Four hundred requests and answer keys](packets) · [Delivery checks](desks.py)

## Reproduce the extension

From the repository root, run `python verify_all.py --history` to replay scores, rebuild the catalog in check mode, compare the four desk packets with the registered inputs and verify the Git versions of protocols. The 800 tasks are fully inspectable offline. To additionally regenerate sourced plans, run `python experiments/extension/reference.py PATH_TO_PINNED_WTQ_CHECKOUT` and `python experiments/extension/register_recipes.py PATH_TO_EXTRACTED_WIKISQL_DATA`. The latter directory contains the dev/test question and table JSONL files. [All outcomes and limitations](../../reports/1000-tasks.md) · [Individual discrepancy reviews](adjudications.tsv)
