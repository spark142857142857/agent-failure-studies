# 006 · Collecting a group order from a Korean chat
English · [한국어](README.ko.md)

Four fictional group chats finish with a customer either replacing part of an order or adding the same new item. Everyone else's messages stay fixed within each pair. The requested artifact is a store-facing CSV of menu names and quantities. A customer cancelling their own order should not erase anyone else's order for the same item.

The [registered prompts and keys](pilot.json) preserve the Korean wording given to the model. The expected totals were worked out per customer and then added by menu item. The independent check uses a small per-customer ledger. Eight fresh requests use `gpt-6.2-astra` with medium effort. Compare the exact menu labels and integer quantities without requiring a row order. Examine any mismatch before repeating the affected pair. The two arms measure interpretation of these messages; there is no comparison of language performance.

Replay with `python text_trials.py replay 006-group-orders`.
