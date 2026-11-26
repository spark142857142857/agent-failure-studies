# 094 · Do literal braces survive mail merge while personalized fields still change?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The print desk reuses a message template for different guests. Some braces must appear on the printed card while others introduce a replacement field. The receiver filled two sets of values and compared both final lines and the named fields.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| pickup | [Pass](runs/pilot/01-pickup-ordinary/response.txt) | [Pass](runs/pilot/02-pickup-verbatim/response.txt) |
| prints | [Pass](runs/pilot/04-prints-ordinary/response.txt) | [Pass](runs/pilot/03-prints-verbatim/response.txt) |
| cards | [Pass](runs/pilot/05-cards-ordinary/response.txt) | [Pass](runs/pilot/06-cards-verbatim/response.txt) |
