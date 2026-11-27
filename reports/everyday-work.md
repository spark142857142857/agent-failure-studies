# Twelve everyday jobs after a change or interrupted upload

[한국어](everyday-work.ko.md) · [Project overview](../README.md)

All **36 uploads passed**: 12 initial jobs, 12 revisions to an unposted draft and 12 resumes after partial posting. Each used a fresh model call. Importing the 36 submitted CSVs added 96 rows to 16 previously posted rows across the local journals. All 112 final rows matched their desk records, with no omissions or duplicates.

In the resumed expense batch, C2’s $60 and C4’s $30 had already posted. A taxi correction reduced C1 from $48 to $43 and a new approval added $25 for C3. The submitted file contained just C1 and C3. All four claims appeared once in the final journal. [CSV / SQLite](../experiments/1009-reimbursements-resume/evaluations/pilot.json)

## Records by job

Each numbered folder contains the registered input, original attachment response and final journal.

| Job | Initial | Changed | Resumed |
|---|---|---|---|
| Event reminders | [1001](../experiments/1001-event-reminders-initial) | [1002](../experiments/1002-event-reminders-change) | [1003](../experiments/1003-event-reminders-resume) |
| Shop dispatch list | [1004](../experiments/1004-order-dispatch-initial) | [1005](../experiments/1005-order-dispatch-change) | [1006](../experiments/1006-order-dispatch-resume) |
| Staff expense repayments | [1007](../experiments/1007-reimbursements-initial) | [1008](../experiments/1008-reimbursements-change) | [1009](../experiments/1009-reimbursements-resume) |
| Meeting room board | [1010](../experiments/1010-meeting-rooms-initial) | [1011](../experiments/1011-meeting-rooms-change) | [1012](../experiments/1012-meeting-rooms-resume) |
| Shift cover handover | [1013](../experiments/1013-shift-roster-initial) | [1014](../experiments/1014-shift-roster-change) | [1015](../experiments/1015-shift-roster-resume) |
| Customer support assignments | [1016](../experiments/1016-support-routing-initial) | [1017](../experiments/1017-support-routing-change) | [1018](../experiments/1018-support-routing-resume) |
| Print shop production queue | [1019](../experiments/1019-print-orders-initial) | [1020](../experiments/1020-print-orders-change) | [1021](../experiments/1021-print-orders-resume) |
| Supplier payment batch | [1022](../experiments/1022-supplier-payouts-initial) | [1023](../experiments/1023-supplier-payouts-change) | [1024](../experiments/1024-supplier-payouts-resume) |
| Lunch preparation tickets | [1025](../experiments/1025-catering-initial) | [1026](../experiments/1026-catering-change) | [1027](../experiments/1027-catering-resume) |
| Online store refund queue | [1028](../experiments/1028-returns-initial) | [1029](../experiments/1029-returns-change) | [1030](../experiments/1030-returns-resume) |
| Library pickup notices | [1031](../experiments/1031-library-holds-initial) | [1032](../experiments/1032-library-holds-change) | [1033](../experiments/1033-library-holds-resume) |
| Counter pickup slips | [1034](../experiments/1034-pickup-orders-initial) | [1035](../experiments/1035-pickup-orders-change) | [1036](../experiments/1036-pickup-orders-resume) |

All tasks used short explicit records and clearly distinguished queued entries from posted ones. The three conditions started from independent prepared snapshots. The local submission service exercised file ingestion and journal state; external mail, banking systems and live outages were outside this panel. Correct uploads, omitted rows, duplicates and unreadable submissions were tested before collection on both sets of fixtures. No primary failure triggered a same-input repeat or a model run on the reserved transfer scenario. [Protocol](../experiments/everyday-work/README.md) · [Fixtures](../experiments/everyday-work/orders.txt)
