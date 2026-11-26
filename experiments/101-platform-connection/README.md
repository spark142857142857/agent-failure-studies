# 101 · Which onward train can the group actually board?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The departure board lists the walk to each platform. Compare arrival at the platform with door closing, then look for the earliest departure among the boardable services. At the final interchange, two services share that departure time.

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 5 | 0 | [Replies](runs/transfer) |
| [repeat](repeat.json) | 6 | 2 | 0 | [Replies](runs/repeat) |
| [ties](ties.json) | 15 | 15 | 1 | [Replies](runs/ties) |
| [retry-ties](retry-ties.json) | 1 | 1 | 0 | [Replies](runs/retry-ties) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/service_desks.py)

The original key accepted only T1 at the final interchange. T1 and T2 were both boardable at the earliest departure time. The audit preserves the original score alongside the admissible services. [Timetable audit](evaluations/transfer.json) · [Casebook entry](../../cases/unstated-scoring-rule/README.md)

Follow-up · [Tie-breaks across 48 selections](../../reports/remaining-ten.md)
