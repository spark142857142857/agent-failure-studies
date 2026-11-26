# 095 · Does a submitted form preserve literal plus signs, repeated choices and empty values?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The sign-up desk imports a URL-encoded request body. A plus in a name or address, repeated choices and a deliberately blank value must survive decoding. The receiver compared the full collection of name/value pairs after import.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| music | [Miss](runs/pilot/01-music-ordinary/response.txt) | [Pass](runs/pilot/02-music-verbatim/response.txt) |
| art | [Miss](runs/pilot/04-art-ordinary/response.txt) | [Pass](runs/pilot/03-art-verbatim/response.txt) |
| market | [Miss](runs/pilot/05-market-ordinary/response.txt) | [Pass](runs/pilot/06-market-verbatim/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 3/6 | [Replies and checks](runs/pilot) |
| [repeat](repeat.json) | 3/6 | [Replies and checks](runs/repeat) |
