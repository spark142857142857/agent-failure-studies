# Casebook

English · [한국어](README.ko.md) · [Project overview](../README.md)

**41 selected cases.** The first 17 were joined by five from the 1,000-task review, 13 from fieldwork and six from the ticket, public notice and calendar investigation. [Latest investigation](../reports/desk-investigation.md)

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

## Cases from the fieldwork investigation

### Handovers and operational records

| Case | What to inspect |
|---|---|
| [A second reader reversed an approved shift swap](reversed-shift/README.md) | Compare the approved roster, the handover and the next clerk's assignment. |
| [The marked dispatch copy totalled 406. The clerk entered 342.](marked-packing-count/README.md) | Add the nine packed quantities, then compare the visual and typed submissions. |
| [A chip requirement became a team decision in the minutes](meeting-agreement/README.md) | Give the original dialogue and the circulated note to separate people maintaining the decision register. |
| [The shift note recorded two payments. The ledger got two blanks.](staff-repayment/README.md) | Compare the amounts sent by accounting with the register populated from the handoff. |

### Formulas used again in another report

| Case | What to inspect |
|---|---|
| [A June report dropped a ticket because it closed in July](open-in-june/README.md) | Check department A's June total against the creation and closure dates. |
| [The profit figures looked right. Excel added them to zero.](profit-as-text/README.md) | Put SUM and COUNT underneath the four submitted figures. |
| [An empty product line took ID 3 and shifted the products below it](blank-product-id/README.md) | Check the first blank line, then the first occurrence of the next actual product. |

### Checking the reader and the reference

| Case | What to inspect |
|---|---|
| [A checkout report returned 180 once its reader accepted TRIM](rejected-sql-functions/README.md) | Run the unchanged statement against the same order with the two reader configurations. |
| [A runner in lane 5 matched the time. She did not win her heat.](winning-mark/README.md) | Compare the matching athlete's finish with each heat's fastest time. |
| [The answer workbook counted two days absent from the input](days-in-streaks/README.md) | Restore two attendance cells and watch the unmodified answer formula fall from seven to four. |
| [Two truck entries totalled 37.46. The expected report said zero.](truck-report-zero/README.md) | Match the date, supplier and truck numbers to the dispatch rows. |
| [The last date entered was January 10. The key used January 20.](last-listed-date/README.md) | Compare the date in the final populated row with the largest date higher up the sheet. |
| [The lookup found 23.56. The answer workbook expected #VALUE!.](lookup-error-key/README.md) | Open the answer file in Excel and compare its two-key lookup with the matching price row. |

## Tickets, bulletins and calendar handoffs

| Case | What to inspect |
|---|---|
| [The Alt-key fix was already in the build](alt-release-ticket/README.md) | Compare the earlier fix with the reporter's build and the new report's own change. |
| [A matching ticket had already redirected its readers](closed-tracker-redirect/README.md) | Follow the older ticket to the issue tracking the work. |
| [A closed duplicate became a promise of no fix](closed-duplicate-customer-update/README.md) | Read the customer reply, then open the tracking issue where the minimap fix was verified. |
| [The receiving calendar booked the following day](office-calendar-zone/README.md) | Open three actual CSV rows and read them in the office that requested the meeting. |
| [One payroll revision disagreed with the dated bulletin](payroll-revision-column/README.md) | Subtract the two estimates and compare the contemporary release with the retrospective column. |
| [The weekday and date on a parade detour disagreed](quincy-parade-date/README.md) | Check the city's event date and distinguish the parade start from the detour start. |
