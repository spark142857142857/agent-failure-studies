# 093 · Does the station player recover the requested file, title and duration for each slot?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The radio desk reads numbered PLS entries by their index. It must preserve a repeated track in its later slot, treat title punctuation literally and carry an unknown duration as −1. The receiver parsed the saved reply and compared the ordered slots.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| gallery | [Miss](runs/pilot/01-gallery-ordinary/response.txt) | [Pass](runs/pilot/02-gallery-verbatim/response.txt) |
| late | [Miss](runs/pilot/04-late-ordinary/response.txt) | [Pass](runs/pilot/03-late-verbatim/response.txt) |
| morning | [Miss](runs/pilot/05-morning-ordinary/response.txt) | [Pass](runs/pilot/06-morning-verbatim/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [Replies and checks](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [Replies and checks](runs/repeat) |
