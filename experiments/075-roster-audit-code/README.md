# 075 · Would a fresh author write a checker that misses the same row?

English · [한국어](README.ko.md)

A roster auditor loops over rows and records each nonblank badge. We asked fresh authors to complete the expression that gives the loop its last row. Eight independent model runs received the ordinary requirement to include every stored badge. Eight saw the same requirement plus a reminder that the last registration might be hidden or filtered. We evaluated their read-only expressions in a fresh Excel instance and compared the rows the loop would visit with actual worksheet XML. [Prompts and randomized order](pilot.json) · [Download the 48 tested workbooks](workbooks.zip)

| Authors | Correct for every one of 32 recipient workbooks | Correct for every one of 16 new layouts |
|---|---:|---:|
| Ordinary request | 1/8 | 1/8 |
| Explicitly mention the hidden final registration | 8/8 | 8/8 |
| Fresh repeats of the ordinary request | 0/4 | 0/4 |

Six of the first eight ordinary responses used an `End(xlUp)` expression. Each omitted badges from 12 of the 32 primary inventories and all 16 new layouts. One author used Excel’s `Find` on column A. That expression failed on six of the 32 primary workbooks, all with an AutoFilter; it worked on the manually hidden counterparts. One ordinary author and all eight reminded authors used the end of the used range. Each produced complete inventories on both sets. The four repeat authors all chose the end-up approach. The pilot and repeat produced 20 fresh model responses. Testing one expression on 48 files gives 48 workbook observations for that response. [Actual Find expression](runs/pilot/02-ordinary/response.txt) · [Actual passing response to the ordinary prompt](runs/pilot/12-ordinary/response.txt) · [Pilot native bounds](evaluations/pilot.json) · [Repeat native bounds](evaluations/repeat.json)

The package preserves the actual worksheet XML and removes authorship and local directory metadata. Offline verification opens all 48 workbook packages and checks every stored badge. To recompute the bounds with Windows desktop Excel and pywin32, run `python experiments/075-roster-audit-code/verify_keys.py --native`. The interpreter translates supported read-only operations to Excel COM calls. Every submitted expression was supported on these fixtures. [Original error in the study’s own code](../../cases/last-stored-row/README.md)

We also applied a hypothetical gate that approves when the inventory equals the opt-in list. Six of eight ordinary pilot responses would each have approved eight prohibited whole-workbook deliveries. The Find expression missed badges but triggered no false approval under this exact rule. On the consent-sorted walking roster it returned row 1 and yielded an empty inventory. All four additional ordinary responses would have approved the eight prohibited deliveries. No file was sent.
