# 102 · How many rooms must the organiser open?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A class leaves its room unavailable during reset. The paired bookings move one start across the previous room’s release time. Counting only classes in session can understate how many rooms to open.

| Collection | Completed | Passed | Interrupted | Records |
|---|---:|---:|---:|---|
| [pilot](pilot.json) | 6 | 6 | 0 | [Replies](runs/pilot) |
| [transfer](transfer.json) | 6 | 6 | 0 | [Replies](runs/transfer) |

The pilot and transfer panels each used three input pairs. Transfer inputs were reserved in advance from the same generator. Fresh collections of interrupted requests appear separately where applicable.

[First condition](runs/pilot/01-form1-a/response.txt) · [Matched condition](runs/pilot/02-form1-b/response.txt) · [Fixture and answer-key source](../series-101-150/service_desks.py)
