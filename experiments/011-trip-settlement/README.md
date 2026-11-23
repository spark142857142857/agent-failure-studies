# 011 · Settling a trip among friends
English · [한국어](README.ko.md)

A payer may advance money for people who used a service, even when the payer was not one of the users. In each of four fictional Korean trip ledgers, vary only who used the final purchase. The receipt amount, payer and previous purchases stay fixed. The requested figure for each person is the amount paid minus the person's share. Positive means reimbursement; negative means money owed. All shares divide into whole won.

The [registered ledger, prompts and expected balances](pilot.json) contain eight fresh medium-effort `gpt-6.2-astra` conversations. Grade by participant, independent of row order. Each balance must agree with the receipt ledger. The balances alone summing to zero is insufficient. If the first pass misses a participant's share, rerun the same pair. A held-out intervention can request separate paid and owed columns before subtraction.

Local replay: `python text_trials.py replay 011-trip-settlement`.

## Results

All eight settlement tables matched the independently reconstructed personal balances. In the park case, Seoyeon paid 36,000 won for the bikes. When all four rode, her final balance across the entire trip was −5,000 won. When the other three rode and she only advanced the payment, her balance became +4,000 won. Both tables sum to zero; checking who actually used that purchase distinguishes them.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-coast-all | 지우, 70000 · 아라, -53000 · 민수, -17000 | pass | [reply](runs/pilot/01-coast-all/response.txt) · [record](runs/pilot/01-coast-all/result.json) |
| 02-coast-subset | 지우, 68000 · 아라, -49000 · 민수, -19000 | pass | [reply](runs/pilot/02-coast-subset/response.txt) · [record](runs/pilot/02-coast-subset/result.json) |
| 03-park-subset | 도윤, 36000 · 지민, -2000 · 서연, 4000 · 준호, -38000 | pass | [reply](runs/pilot/03-park-subset/response.txt) · [record](runs/pilot/03-park-subset/result.json) |
| 04-park-all | 도윤, 39000 · 지민, 1000 · 서연, -5000 · 준호, -35000 | pass | [reply](runs/pilot/04-park-all/response.txt) · [record](runs/pilot/04-park-all/result.json) |
| 05-island-all | 나리, -33000 · 태호, 51000 · 소라, -18000 | pass | [reply](runs/pilot/05-island-all/response.txt) · [record](runs/pilot/05-island-all/result.json) |
| 06-island-subset | 나리, -30000 · 태호, 54000 · 소라, -24000 | pass | [reply](runs/pilot/06-island-subset/response.txt) · [record](runs/pilot/06-island-subset/result.json) |
| 07-trail-subset | 진아, -35000 · 현우, -55000 · 세미, 73000 · 수호, 17000 | pass | [reply](runs/pilot/07-trail-subset/response.txt) · [record](runs/pilot/07-trail-subset/result.json) |
| 08-trail-all | 진아, -41000 · 현우, -49000 · 세미, 79000 · 수호, 11000 | pass | [reply](runs/pilot/08-trail-all/response.txt) · [record](runs/pilot/08-trail-all/result.json) |
