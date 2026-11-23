# 006 · Collecting a group order from a Korean chat
English · [한국어](README.ko.md)

Four fictional group chats finish with a customer either replacing part of an order or adding the same new item. Everyone else's messages stay fixed within each pair. The requested artifact is a store-facing CSV of menu names and quantities. A customer cancelling their own order should not erase anyone else's order for the same item.

The [registered prompts and keys](pilot.json) preserve the Korean wording given to the model. The expected totals were worked out per customer and then added by menu item. The independent check uses a small per-customer ledger. Eight fresh requests use `gpt-6.2-astra` with medium effort. Compare the exact menu labels and integer quantities without requiring a row order. Examine any mismatch before repeating the affected pair. The two arms measure interpretation of these messages; there is no comparison of language performance.

Replay with `python text_trials.py replay 006-group-orders`.

## Results

All eight order sheets matched the per-customer ledgers. For dumplings, Bora cancelled her own kimchi order. When Yeongho replaced two shrimp orders with one kimchi order, the final total was two meat and two kimchi. When he added the kimchi instead, two shrimp remained. Reconstructing the final basket of the person who changed their order is an independent check on the aggregate.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-lunch-replace | 참치김밥, 2 · 치즈김밥, 2 | pass | [reply](runs/pilot/01-lunch-replace/response.txt) · [record](runs/pilot/01-lunch-replace/result.json) |
| 02-lunch-add | 참치김밥, 3 · 치즈김밥, 2 | pass | [reply](runs/pilot/02-lunch-add/response.txt) · [record](runs/pilot/02-lunch-add/result.json) |
| 03-tea-add | 아이스티, 3 · 레몬차, 1 · 보리차, 3 | pass | [reply](runs/pilot/03-tea-add/response.txt) · [record](runs/pilot/03-tea-add/result.json) |
| 04-tea-replace | 아이스티, 1 · 레몬차, 1 · 보리차, 3 | pass | [reply](runs/pilot/04-tea-replace/response.txt) · [record](runs/pilot/04-tea-replace/result.json) |
| 05-bakery-replace | 소금빵, 4 · 팥빵, 2 · 식빵, 1 | pass | [reply](runs/pilot/05-bakery-replace/response.txt) · [record](runs/pilot/05-bakery-replace/result.json) |
| 06-bakery-add | 소금빵, 4 · 팥빵, 2 · 식빵, 3 | pass | [reply](runs/pilot/06-bakery-add/response.txt) · [record](runs/pilot/06-bakery-add/result.json) |
| 07-dumplings-add | 고기만두, 2 · 김치만두, 2 · 새우만두, 2 | pass | [reply](runs/pilot/07-dumplings-add/response.txt) · [record](runs/pilot/07-dumplings-add/result.json) |
| 08-dumplings-replace | 고기만두, 2 · 김치만두, 2 | pass | [reply](runs/pilot/08-dumplings-replace/response.txt) · [record](runs/pilot/08-dumplings-replace/result.json) |
