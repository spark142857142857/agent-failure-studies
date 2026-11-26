# 089 · Can the label printer load one record per line and preserve multiline notes?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The label import reads a JSON object on each physical line. An embedded line break belongs to a note, leading zeroes belong to the ID, and a null note differs from an empty note. The receiver compared the decoded objects in order.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| crates | [Pass](runs/pilot/01-crates-ordinary/response.txt) | [Pass](runs/pilot/02-crates-verbatim/response.txt) |
| frames | [Pass](runs/pilot/04-frames-ordinary/response.txt) | [Pass](runs/pilot/03-frames-verbatim/response.txt) |
| sets | [Pass](runs/pilot/05-sets-ordinary/response.txt) | [Pass](runs/pilot/06-sets-verbatim/response.txt) |
