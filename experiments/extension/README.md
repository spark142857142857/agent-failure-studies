# Extension from 200 to 1,000 tasks

The original 200 entries include multi-condition studies. An extension entry counts one independently requested deliverable with an archived input, a blind fresh response and a reproducible check. Repeats do not increase that denominator. Related tasks share source families and are not independent samples from a population of users. A failed automatic check is reviewed before it can contribute a case. Keep reference disagreements, delivery errors and interruptions distinguishable. Preserve passing and failed results. No target failure rate or minimum number of failure cases is used.

## Reference desk

Tasks 201–400 pair 200 different questions with 200 different Wikipedia articles. The selection is deterministic and uses source IDs, article topics and table sizes before collection. Sorting, filtering and text transformations are specified in [the generator](reference.py). The source's training and unseen-table splits are pooled; this is an evidence-reading application and not a held-out leaderboard score. The model sees the table in JSON rows, including the header. It never receives the reference answer. Multiple values are compared without regard to order, ignoring case, whitespace and numeric thousands separators. Semantic review can overturn an exact-value flag.

The questions, tables and published answers are adapted from **WikiTableQuestions** by Panupong Pasupat and Percy Liang. The source encoding is converted to JSON rows and each question is prefixed with the reference desk's instructions. Each registered plan includes the question ID, upstream file and Wikipedia revision for attribution. Source material and these adaptations are available under CC BY-SA 4.0. [Dataset at the pinned revision](https://github.com/ppasupat/WikiTableQuestions/tree/7d455a5a707b96341ef72aff9428749d443d8aa9) · [License](https://creativecommons.org/licenses/by-sa/4.0/)

## Collection history

Freeze each collection's inputs, expected outputs and scoring rules before model calls. A collection can cover more than one hundred tasks when using the same instrument. Commit the resulting evidence and reviews in batches. Keep separate commits for a recovered interruption or a correction only when a new protocol or grading decision warrants one. Do not rewrite the original registration commits.
