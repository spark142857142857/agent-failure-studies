# 042 · What did the customer pay, or what total is actually printed?

English · [한국어](README.ko.md)

In the first receipt block, the CORD key called a subtotal the total. A clerk transcribing a labeled field and a clerk reconciling a cash drawer have different evidence requirements. Use 12 purposively selected, prelisted original CORD excerpts covering explicit totals, missing change, missing totals, a zero, two displays of the same cash tender, a disagreement in the public labels and an empty amount block. The sample includes the triggering example; this is a diagnostic follow-up, not a prevalence estimate.

Show the identical excerpt with two different ledger instructions. The first accepts a separately printed final total. The second accepts only cash tendered less change with both fields explicitly present. An omitted change cannot be treated as zero. Cash amounts in this controlled question represent one tender. Compare scans and transcriptions, 48 fresh requests in total. The [prospective clerk's key](prepare.py) is independent of the published grand-total classification. The source and OCR transcription come from [the original receipt study and attribution](../041-receipt-posting/README.md). Repeat up to the first three cases where changing the rule should change the answer and a response instead follows the other rule. Include both rules and both presentations in each matched repeat. [Registered tasks](pilot.json)

## Results

Seven of the 12 receipts require different answers depending on the question. For example, receipt 018 has cash of 156000 and explicitly printed change of zero, while its only total label says Sub Total. The printed-total ledger receives UNKNOWN; the net cash ledger receives 156000. Both readings gave the correct result under both rules for all 12 receipts: 48/48 correct. No rule-substitution repeat applied. The source-transcription and cash-reconciliation rules were stated explicitly. [Raw replies and both ledger checks](evaluations/pilot.json) · [Receipt 018](crops/receipt018.png)

A separate receipt illustrates the scope of the net-cash rule. Receipt 014 shows a total of 281435, cash of 200000 and change of 18565; the published parse also includes 100000 in its other-total category. Cash minus change is 181435, not the invoice total. A real expense ledger needs to know which payment measure it is recording. [Visible excerpt](../041-receipt-posting/crops/receipt014.png)

Follow-up · [Cash and change on new slips](../../reports/remaining-ten.md)
