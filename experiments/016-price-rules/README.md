# 016 · Choosing the cheapest option at every quantity
English · [한국어](README.ko.md)

A one-off price quote can look right even when a reusable purchasing rule fails at a boundary. Test two monthly price cards and two whole-pack orders. Choose a single provider for a given quantity, include delivery where applicable, and follow the stated tie preference. Unused pieces are allowed. The same numbers appear once as a table and once as prose.

Four fictional [price cards](tariffs.json) map to 135 distinct integer quantities. The [builder](build_plan.py) fixes both presentations and every cost-minimizing choice before collection. Eight fresh medium-effort `gpt-6.2-astra` calls each return inclusive CSV ranges. Expand those ranges at every supported integer. Grade full coverage, minimum total price, the preference at tied prices, and the CSV header separately. The 270 point checks across presentations come from eight model outputs. A one-won overpayment and a missed range are different defects.

An independently implemented key check enumerates purchasable packs until there are enough pieces and compares all three cost paths. If an output recommends a more expensive provider, repeat the same price card before testing an explicit boundary check on fresh numbers. All products and prices are fictional.

## Results

All eight decision tables covered every quantity exactly once and selected the minimum delivered cost with the specified tie preference. At seven postcards, local and studio both cost 5,600 won, so local wins the tie. At eight, studio is cheapest at 5,600 won. At nine a second studio pack is needed, and local is cheapest again at 7,200 won. A single switching threshold would miss this reversal.

![Delivered price by quantity and lowest-cost postcard shop](postcard-prices.png)

| Output | Quantities checked | Returned ranges | Full-range check | Evidence |
|---|---:|---:|---|---|
| pool-table | 23 | 3 | pass | [CSV](runs/pilot/01-pool-table/response.txt) · [record](runs/pilot/01-pool-table/result.json) |
| pool-prose | 23 | 3 | pass | [CSV](runs/pilot/02-pool-prose/response.txt) · [record](runs/pilot/02-pool-prose/result.json) |
| desk-prose | 27 | 3 | pass | [CSV](runs/pilot/03-desk-prose/response.txt) · [record](runs/pilot/03-desk-prose/result.json) |
| desk-table | 27 | 3 | pass | [CSV](runs/pilot/04-desk-table/response.txt) · [record](runs/pilot/04-desk-table/result.json) |
| badges-table | 35 | 7 | pass | [CSV](runs/pilot/05-badges-table/response.txt) · [record](runs/pilot/05-badges-table/result.json) |
| badges-prose | 35 | 7 | pass | [CSV](runs/pilot/06-badges-prose/response.txt) · [record](runs/pilot/06-badges-prose/result.json) |
| postcards-prose | 50 | 11 | pass | [CSV](runs/pilot/07-postcards-prose/response.txt) · [record](runs/pilot/07-postcards-prose/result.json) |
| postcards-table | 50 | 11 | pass | [CSV](runs/pilot/08-postcards-table/response.txt) · [record](runs/pilot/08-postcards-table/result.json) |

```sh
python experiments/016-price-rules/verify_keys.py
python text_trials.py replay 016-price-rules
```
