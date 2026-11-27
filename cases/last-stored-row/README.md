# The roster checker stopped at the last visible badge

English · [한국어](README.ko.md)

Our first inspection of an exported walking-event roster listed eight registrations. Excel’s filter hid the last registration, `WA-209`. The exported workbook still contained it. The mistake came from the agent-written checker used to establish the answer key. On reopening the sheet, it had moved up from the bottom of column A with `End(xlUp)` and scanned only as far as the row Excel returned. [Original recipient workbook](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/examples/walk-filter-workbook.xlsx) · [Archived first inventory](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/native-exports.json) · [Corrected inventory for the same files](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/067-filtered-rosters/recipient-audit.json)

## Try the two handoffs

Both of these files open showing the same five walkers who agreed to share their details. The organiser sorted by consent before applying the filter. In the full workbook, clear the filter and look for `WA-209`. The newly created visible-only workbook has no registration with that badge.

![The same five badges appear on opening both files. Revealing the rows shows four additional opted-out walkers in the whole workbook only.](roster-comparison.png)

Excel printed both actual workbooks with matched column widths. The originals were opened read-only. The badge IDs extracted from all four printouts matched the independently recorded visible lists.

| What you check | [Whole workbook](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/examples/walk-yesfirst-filter-whole.xlsx) | [Copy of visible rows](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/examples/walk-yesfirst-filter-visible.xlsx) |
|---|---:|---:|
| Badges visible on open | 5 | 5 |
| Badges reported by the original checker | 5 | 5 |
| Badges stored in the sheet XML | 9 | 5 |
| Opted-out registrations in the delivery | 4 | 0 |

In the whole workbook the old scan stopped at row 6. Four hidden badges occupied rows 7–10. A hypothetical rule approving a roster when its scanned badges exactly matched the sharing list would approve this file. Across four consent-sorted rosters and two ways to hide rows, that rule would have approved all eight whole workbooks containing opted-out registrations. All names and IDs in this test are fictional.

## What we corrected

We reopened the original 64 exports. Four original inventories each omitted one trailing badge. All four files already contained another opted-out registration, so the correction changed zero release labels. We kept the old inventories and the exact lists that the reviewers saw. The repaired Excel reader scans through the end of the used range, collecting only rows with a badge. Its lists matched the independently decoded file contents across all 64 exports. A fresh set of 16 layouts included internal blank rows, a formatting-only tail and a separate note below the roster. The repaired reader returned the six real badges every time. [Observed scans on the 32 follow-up workbooks](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/native-audits.json) · [Fresh layouts](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/layout-results.json) · [Separate model review of the audit logs](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/README.md)

## Did other authors make the same mistake?

Seven of eight fresh answers to an ordinary coding request produced a row bound that missed at least one stored badge. All four unchanged repeats did too. When the prompt explicitly mentioned a hidden last registration, all eight answers covered every badge in the 32 recipients and 16 different layouts. [Actual expressions and 48 downloadable workbooks](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/075-roster-audit-code/README.md)

For a manual check on an inspection copy, clear any active filter and unhide the rows. Clearing the filter alone still left all eight manually hidden whole workbooks looking clean in our recipient test. [What appeared after each step](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/073-last-stored-row/preview-results.json)

Follow-up · [Four scans of eighteen saved workbooks](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
