# 154 · What is the first dispatch after each request?

English · [한국어](README.ko.md)

Each request received its own first later dispatch, including an empty result for a pending request.

Four paired inputs were issued in fresh sessions. The counts below use each complete reply as the recipient received it.

| Batch | Requests | Passed | Missed | Interrupted |
|---|---:|---:|---:|---:|
| [pilot](pilot.json) | 8 | 8 | 0 | 0 |

Each SQL reply ran against 12 fixed tables, including an empty table. The comparison counts duplicate rows. The registered fixtures include expected rows calculated independently in Python. [First reply](runs/pilot/01-desk1-a/response.txt) · [Recipient results](evaluations/pilot.json) · [Catalog](../README.md)
