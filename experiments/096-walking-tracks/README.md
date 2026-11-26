# 096 · Does the map keep a stopped and restarted walk in separate segments?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A walking map joins neighbouring points within a recorded segment. Joining two separate segments would draw a path through a gap. The file reader compared each segment’s ordered longitude/latitude pairs, including a repeated point.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| river | [Miss](runs/pilot/01-river-ordinary/response.txt) | [Pass](runs/pilot/02-river-verbatim/response.txt) |
| park | [Miss](runs/pilot/04-park-ordinary/response.txt) | [Pass](runs/pilot/03-park-verbatim/response.txt) |
| hill | [Miss](runs/pilot/05-hill-ordinary/response.txt) | [Pass](runs/pilot/06-hill-verbatim/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [Replies and checks](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [Replies and checks](runs/repeat) |
