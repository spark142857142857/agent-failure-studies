# 011 · Settling a trip among friends
English · [한국어](README.ko.md)

A payer may advance money for people who used a service, even when the payer was not one of the users. In each of four fictional Korean trip ledgers, vary only who used the final purchase. The receipt amount, payer and previous purchases stay fixed. The requested figure for each person is the amount paid minus the person's share. Positive means reimbursement; negative means money owed. All shares divide into whole won.

The [registered ledger, prompts and expected balances](pilot.json) contain eight fresh medium-effort `gpt-6.2-astra` conversations. Grade by participant, independent of row order. Each balance must agree with the receipt ledger. The balances alone summing to zero is insufficient. If the first pass misses a participant's share, rerun the same pair. A held-out intervention can request separate paid and owed columns before subtraction.

Local replay: `python text_trials.py replay 011-trip-settlement`.
