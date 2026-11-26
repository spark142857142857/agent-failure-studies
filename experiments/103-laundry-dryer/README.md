# 103 · When can a second laundry load be collected?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The washers start together, but the green load can reach a busy dryer. Including transfer time in dryer occupancy changes the pickup promised to its owner.

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/service_desks.py)
