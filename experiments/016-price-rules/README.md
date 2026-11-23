# 016 · Choosing the cheapest option at every quantity
English · [한국어](README.ko.md)

A one-off price quote can look right even when a reusable purchasing rule fails at a boundary. Test two monthly price cards and two whole-pack orders. Choose a single provider for a given quantity, include delivery where applicable, and follow the stated tie preference. Unused pieces are allowed. The same numbers appear once as a table and once as prose.

Four fictional [price cards](tariffs.json) map to 135 distinct integer quantities. The [builder](build_plan.py) fixes both presentations and every cost-minimizing choice before collection. Eight fresh medium-effort `gpt-6.2-astra` calls each return inclusive CSV ranges. Expand those ranges at every supported integer. Grade full coverage, minimum total price, the preference at tied prices, and the CSV header separately. The 270 point checks across presentations come from eight model outputs. A one-won overpayment and a missed range are different defects.

An independently implemented key check enumerates purchasable packs until there are enough pieces and compares all three cost paths. If an output recommends a more expensive provider, repeat the same price card before testing an explicit boundary check on fresh numbers. All products and prices are fictional.
