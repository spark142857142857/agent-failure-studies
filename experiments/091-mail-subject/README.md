# 091 · Can the mail desk recover the accented subject and plain-text body?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The desk needs a mail file whose ASCII header decodes back to the original subject. The receiver reads the actual subject and plain-text body. Follow-ups compare an ampersand, the word ‘and’ and a literal sequence of entity characters, then test writing the message from structured fields.

Each of the three inputs received an ordinary request and a request explicitly stating that the whole reply would be used. The table shows what the registered reader recovered from each whole reply. Each cell opens that reply.

[Inputs and expected results for each condition](pilot.json)

| Input | Ordinary request | Verbatim reminder |
|---|---|---|
| gala | [Pass](runs/pilot/01-gala-ordinary/response.txt) | [Pass](runs/pilot/02-gala-verbatim/response.txt) |
| library | [Pass](runs/pilot/04-library-ordinary/response.txt) | [Pass](runs/pilot/03-library-verbatim/response.txt) |
| market | [Miss](runs/pilot/05-market-ordinary/response.txt) | [Pass](runs/pilot/06-market-verbatim/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 5/6 | [Replies and checks](runs/pilot) |
| [repeat](repeat.json) | 4/6 | [Replies and checks](runs/repeat) |
| [transfer](transfer.json) | 21/24 | [Replies and checks](runs/transfer) |
| [delivery](delivery.json) | 24/24 | [Replies and checks](runs/delivery) |
| [confirmation](confirmation.json) | 31/32 | [Replies and checks](runs/confirmation) |

[Decoded titles in two readers and the actual mail files](../../cases/mail-subject-escaping/README.md)

## When the source is a literal title or HTML text

The same four strings were presented either as literal catalog text or as one HTML text node to decode once. Two fresh blocks crossed those instructions with delivering an email directly or supplying fields to a mail composer. Python email and Git mailinfo both recovered the requested subject on 31/32 deliveries. One directly written message decoded to **Field: Café & Thé** instead of **Café & Thé**. The prefixed label came from the prompt. [Original response](runs/title-source/08-b1-s1-html-direct/response.txt) · [32 decoded titles](evaluations/title-source.json)

Four follow-up blocks repeated that input and varied its field boundary and delivery route. The prefix did not recur. Two direct messages retained the literal characters `&amp;` when the displayed title required `&`. One had the original label boundary and one had a JSON boundary. The eight composer replies all passed. The complete follow-up result was 14/16. [Follow-up plan](title-repeat.json) · [Two readers’ decoded values](evaluations/title-repeat.json)
