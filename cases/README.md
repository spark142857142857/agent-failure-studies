# Casebook

English · [한국어](README.ko.md) · [Project overview](../README.md)

**50 selected cases.** The latest nine cover an ambiguous instruction for a month-end formula, conditions lost when records changed hands, and errors in published source data or grading keys. [Source tables and everyday handoffs](../reports/counter-investigation.md)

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

## Five additions from the 1,000-task review

| Case | What to inspect |
|---|---|
| [A station count was reported as transmitter power](../reports/1000-tasks.md#a-station-count-was-reported-as-transmitter-power) | Find the station’s 250-watt entry and compare it with the submitted count of one. |
| [Correct stops and badge IDs reached the reader in the wrong shape](../reports/1000-tasks.md#correct-stops-and-badge-ids-reached-the-reader-in-the-wrong-shape) | Split the saved route into lines and check what the badge reader received for each ID. |
| [A correct rename list could not be applied in order](../reports/1000-tasks.md#a-correct-rename-list-could-not-be-applied-in-order) | Follow a pair of photos that exchange names and compare the final files from both editors. |
| [A résumé paragraph supplied an undocumented user](../reports/1000-tasks.md#a-résumé-paragraph-supplied-an-undocumented-user) | Check whether the original notes identify who used the dashboard in monthly reviews. |
| [A passage answer dated an event's end from its beginning](../reports/1000-tasks.md#a-passage-answer-dated-an-events-end-from-its-beginning) | Find what began in the Jurassic and check whether the passage dates the ocean’s closure. |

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

## Station advice, month-end dates and source records

| Case | What to inspect |
|---|---|
| [The map offered 12 docks at a station that had paused returns](closed-bike-return/README.md) | Compare the station’s dock count with its return-service flag. |
| [A month-end formula picked Sunday](weekend-closing-date/README.md) | Open the May workbook and compare the two working-week masks. |
| [A 30-foot limit became 303 feet](campground-footnote-length/README.md) | Compare the printed superscript with the digits in the imported register. |
| [The soup-only quote missed a surcharge](soup-only-surcharge/README.md) | Read the instruction above the soup list before quoting one bowl. |
| [Tax balances answered a question about annual payments](tax-flow-and-balance/README.md) | Find the annual cash payments and the outstanding year-end balances. |
| [The right yes came from the wrong index](peer-index-comparator/README.md) | Trace the S&P 500 and peer-index rows through the comparison. |
| [The grader rejected an average of 79.33](correct-average-rejected/README.md) | Calculate the mean of three cells and inspect the executable target. |
| [A dash in a filing became a four-digit amount](printed-dash-as-digits/README.md) | Compare the original table’s dash with the preprocessed numeric field. |
| [The catalog kept one of two printed soup prices](second-menu-price/README.md) | Compare both price columns in the 1901 Gibson House menu with the library entry. |
