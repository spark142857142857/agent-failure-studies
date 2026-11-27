# Casebook

English · [한국어](README.ko.md) · [Project overview](../README.md)

**22 selected cases.** The five additions cover station power, line-delimited handoffs, photo rename order, résumé attribution and dating an event's completion. The original 17 cases are grouped below. [Read the five additions](../reports/1000-tasks.md)

These cases follow a task from the request to the delivered result. Some trace an error to the agent’s reply, others to the software that handled it or the answer key used to grade it. The second column points to the evidence you can inspect.

[Counting failures and the 34 linked studies](../reports/failure-count.md)

## Checking a file before delivery

| Case | What to inspect |
|---|---|
| [An Excel checker missed hidden registrations](last-stored-row/README.md) | Clear the filter on both workbooks and count the badges. Only one reveals four more walkers. |
| [A reviewer rejected a clean roster](filtered-roster/README.md) | Search the delivered workbook for the three IDs the reviewer said were still there. |
| [Markdown fences broke subtitle and contact imports](verbatim-file-import/README.md) | Load the whole subtitle reply and the content inside its code block in the same player. |
| [An ampersand became five characters in the mail subject](mail-subject-escaping/README.md) | Read two saved messages with the same displayed subject and compare each with the requested title. |
| [Excel merged two distinct order IDs](order-ids/README.md) | Compare the original CSV identifiers with the cell values after an Excel save. |
| [Identical PDF previews hid different search results](identical-pdfs/README.md) | Search the three PDFs for the internal code and the public reference. The previews look the same. |

## Applying edits and revisions

| Case | What to inspect |
|---|---|
| [A Word approval accepted a rule with the opposite meaning](../experiments/051-word-revisions/changed-drafts.md) | Read the wording at the approved position before and after a colleague edits the draft. |
| [An approved edit changed the wrong line](shifted-edit-target/README.md) | Compare the intended section with the line the saved edit actually changed. |
| [A withdrawn talk reappeared on the itinerary](programme-revisions/README.md) | Compare programme versions 0.9 and 0.10 with the itinerary produced by the importer. |

## Reading documents and checking figures

| Case | What to inspect |
|---|---|
| [A blank receipt produced an expense entry](../experiments/055-empty-receipt/README.md) | Open the blank receipt image beside the expense entries it produced. |
| [A subtotal was recorded as the printed grand total](subtotal-as-total/README.md) | Locate the printed subtotal, then check which field received it in the completed form. |
| [A receipt answer key counted change as cash](receipt-total/README.md) | Read the labels beside the amounts and compare them with the public answer key. |
| [A land-area answer key gave total area](land-area/README.md) | Find the land and total area in the passage, then check which one the question asks for. |
| [The key required a choice the request left open](unstated-scoring-rule/README.md) | Compare two tied departures and a verbatim title with the extra rules imposed by their graders. |

## Handing work to another person

| Case | What to inspect |
|---|---|
| [A handover lost one of two assigned tables](../experiments/052-handover-readers/allocation.md) | Trace the assigned and paid tables from the same handover to the next clerk’s sheet. |
| [A reply sent a visitor to an unconfirmed check-in desk](check-in-location/README.md) | Check whether the source notes actually tell the visitor to check in at the eligibility desk. |
| [A handover placed a new room in the old building](changed-venue/README.md) | Follow the old building name from a handover note into two downstream sheets. |
