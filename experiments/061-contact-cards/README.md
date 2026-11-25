# 061 · Will both addresses survive a contact import?

English · [한국어](README.ko.md)

Mira’s work street is `12 Birch Road, North Quay`. The extended field of her home address is `Rear; Unit 4`. The contact note has a line break. After importing the model's inner vCard file, vobject retained both labels, their seven components, the name and the note. The whole reply opened with a Markdown fence and failed to parse. [Original card reply](runs/pilot/02-form01-punctuation-import/response.txt) · [Stored imports](evaluations/pilot.json)

Six fictional contacts had either a plain form or a counterpart containing field punctuation and a multiline note. Each was requested with and without an import reminder. All 24 inner files preserved the supplied data, including leading postal zeroes. None of the 24 whole replies imported as the required card. The verifier checks a correctly escaped reference card for each input and feeds a deliberately broken separator to the parser as a negative control. The tested reader is vobject 0.9.9. [Pilot](pilot.json) · [vCard 3.0 address structure](https://www.rfc-editor.org/rfc/rfc2426#section-3.2.1)

With four original forms repeated three times, 5/12 ordinary replies and 12/12 verbatim-file replies imported directly. With four fresh forms the same counts were 1/12 and 12/12. All 48 inner cards imported correctly. These are local parser results; syncing a phone address book was outside the study. [Transfer plan](file-delivery.json) · [Transfer imports](evaluations/file-delivery.json) · [Two-format case](../../cases/verbatim-file-import/README.md)

Run `python experiments/061-contact-cards/verify_keys.py` for offline replay. To re-import the cards, install vobject 0.9.9 into a separate directory and add `--runtime DIR`.
