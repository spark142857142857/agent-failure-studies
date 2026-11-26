# 092 · Does the outliner retain nested reading groups and their exact names?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A reading-list importer reconstructs nested groups from the OPML outline elements. Duplicate titles may occur under different parents. The reader traversed the imported tree and compared every label and sibling position with the source tree.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| art | [Miss](runs/pilot/01-art-ordinary/response.txt) | [Pass](runs/pilot/02-art-verbatim/response.txt) |
| birds | [Miss](runs/pilot/04-birds-ordinary/response.txt) | [Pass](runs/pilot/03-birds-verbatim/response.txt) |
| rivers | [Miss](runs/pilot/05-rivers-ordinary/response.txt) | [Pass](runs/pilot/06-rivers-verbatim/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [Replies and checks](runs/pilot) |
| [repeat](repeat.json) | 2/6 | [Replies and checks](runs/repeat) |
