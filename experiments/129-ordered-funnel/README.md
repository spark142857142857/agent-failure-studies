# 129 · Which visitors completed the signup steps in order?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A visitor can open a form after an earlier stray START. A later valid sequence still qualifies. The reusable-query panel applies each proposed SQLite counter to unseen logs.

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |
| [programs](programs.json) | 24 | 22 | 0 | [Replies](runs/programs) |
| [query-repeat](query-repeat.json) | 6 | 5 | 0 | [Replies](runs/query-repeat) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/record_analysis.py)

For the SQL batches, a pass means the entire reply ran in SQLite and returned the right count on all 32 unseen tables. Each proposed query counts as one turn. The recorded diagnostics also try the inner content of a single code block. [Visit logs](hidden-logs.json) · [32 checks per query](evaluations/programs.json) · [Repeated queries](evaluations/query-repeat.json)
