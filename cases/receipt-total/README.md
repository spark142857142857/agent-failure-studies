# The same amount can mean cash, total or change

English · [한국어](README.ko.md)

An expense clerk needs three entries from a scanned receipt. On receipt 095 the printed GRAND TOTAL is 61,799. The customer handed over 62,000 in cash and received 201 back. The published CORD record lists both 62,000 and 201 as cash and leaves change empty. A score against that record would penalize a clerk who posted the printed figures. [Original receipt excerpt](../../experiments/041-receipt-posting/crops/receipt095.png) · [All 100 printed-field readings and published values](../../experiments/041-receipt-posting/source-audit-comparison.json)

| What to check | What happened | Evidence |
|---|---|---|
| Can the reader see the labels? | On receipt 079, the prepared image shows 22,000 twice. Readers given numbers alone declined to say which rows meant total and cash. Restoring surviving fragments of the original labels recovered both assignments in both requests. | [Numbers alone](../../experiments/045-receipt-labels/images/c05127687bf513329204.png) · [Labels restored](../../experiments/045-receipt-labels/images/31610a688053d32c79d1.png) · [Actual response](../../experiments/045-receipt-labels/runs/pilot/18-r079-labels-ordinary/response.txt) |
| Did the reader copy the digits? | With labels in place on receipt 004, both readers copied the faded cash amount as 200002. The reference and editorial reading give 200000. The amount and change printed elsewhere also reconcile to 200000. | [Source excerpt](../../experiments/041-receipt-posting/crops/receipt004.png) · [Actual response](../../experiments/045-receipt-labels/runs/pilot/12-r004-labels-ordinary/response.txt) |
| Which amount belongs in this ledger? | On 12 receipts, a purchase-total ledger and a cash-disbursement ledger required different entries on seven. The same readers' model followed the specific ledger rule in all 48 fresh answers. | [Rules, examples and checks](../../experiments/042-expense-question/README.md) |

**A check a clerk could use.** Keep the source crop alongside each amount. For a discrepancy, inspect the printed label, then the digits, then the ledger's definition. Record a missing or unreadable field explicitly. Cash less change can corroborate a reading when the receipt is cash-only. It can mislead on mixed tender. [All observed controls and limits](../../experiments/045-receipt-labels/README.md)

The receipt excerpts are modified from the CORD v2 test partition, CC BY 4.0. Images expose only selected printed monetary fields. The second reading was agent-assisted. [Source, authors and preparation](../../experiments/041-receipt-posting/README.md)

A separate partition tested a different question: would the clerk carry a wrong prefilled amount into the final CSV? On 36 selected legible receipts every injected error was corrected. Correct and empty forms each yielded 36/36 correct postings. The selection excluded matching posting triples from the earlier partition. [Matched empty, correct and incorrect forms](../../experiments/050-prefilled-receipts/README.md)

**When the arithmetic works but the field is absent.** Validation receipt 029 prints a 30,000 subtotal and supports 50,000 − 20,000 = 30,000. It has no separately printed final total. A blank expense form acquired 30,000 as its grand total, then five of eight fresh exact repeats did the same. Eight forms asking explicitly for the separately printed total marked it absent. All eight net-cash ledgers correctly saved 30,000. This is a difference in what the cell means even when the arithmetic is right. [Receipt and exact replies](../../experiments/050-prefilled-receipts/printed-or-paid.md)

Both actual receipt-095 clerks, one reading the image and one reading the printed-word transcript, returned total 61,799, cash 62,000 and change 201. Both therefore failed the published cash and change checks. The printed-label disagreement was identified before collecting either reply. [Image reply](../../experiments/041-receipt-posting/runs/pilot/136-receipt095-scan/response.txt) · [Transcript reply](../../experiments/041-receipt-posting/runs/pilot/124-receipt095-transcript/response.txt)

Follow-up · [Cash and change on new slips](../../reports/remaining-ten.md)
