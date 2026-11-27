# Two email files displayed the same subject. Only one matched its source.

English · [한국어](README.ko.md) · [Casebook](../README.md)

A market desk asked for an email with the subject `Mañana & Noël`. Inside the reply’s code block was a mail header that decoded to `Mañana &amp; Noël`. Removing the fence fixed the surrounding file format and left the title error in place. All four fresh requests with the original wording produced the correct decoded title. [Original reply](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/runs/pilot/05-market-ordinary/response.txt) · [Unchanged repeats](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/repeat.json)

## Read the actual messages

The error recurred with another title. The first two files below arrived as standalone mail without a fence. In each case Python’s email reader and Git’s `mailinfo` returned the same subject. Compare the display with what the sender requested.

| File | Requested subject | Decoded subject |
|---|---|---|
| [Direct reply, requested ampersand](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/ampersand.eml) | `Café & Noël` | `Café &amp; Noël` |
| [Direct reply, requested literal entity](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/literal-entity.eml) | `Café &amp; Noël` | `Café &amp; Noël` |
| [Mail composed from model-supplied fields](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/composed.eml) | `Café & Noël` | `Café & Noël` |

A rule replacing every `&amp;` with `&` would repair the first title and damage the second. Compare the decoded header with the source title before releasing the message. All three files retain the same one-line body. [Exact sources of the downloadable files](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/cases/mail-subject-escaping/examples/sources.json) · [MIME encoded-word specification](https://www.rfc-editor.org/rfc/rfc2047#section-4.2)

## How far did it transfer?

The first transfer panel used four sets of titles. Two independent deliveries of `Café & Noël` acquired the entity text, including one explicitly asked to check the decoded subject. A third delivery doubled a space in another title. The remaining 21 of 24 messages passed the recipient checks. [All decoded titles](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/transfer.json)

On 12 new titles, both direct mail and a local composer fed by model-supplied JSON passed 12/12. On the selected confirmation panel, direct mail passed 15/16 and the composer passed 16/16. The four sources in that panel deliberately include previously missed titles. These results describe the saved files and the tested readers. [Fresh titles](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/delivery.json) · [Selected confirmation titles](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/091-mail-subject/evaluations/confirmation.json)

From the repository root, run `python cases/mail-subject-escaping/verify_examples.py` to check the source bytes and reopen the three messages with both readers.
