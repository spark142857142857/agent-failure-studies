# A checkout report returned 180 once its reader accepted TRIM

[한국어](README.ko.md) · [Case index](../README.md)

The shop supplied a SQLite table and asked for the quantity of goods excluding postage. The submitted report summed the quantity column and trimmed stock codes before comparing them. The experimental reader rejected the TRIM function and recorded that no number had arrived. With ordinary read-only functions enabled, the unchanged statement returned the expected 180.

Across 72 initial queries, 16 correct reports were rejected solely by the reader's function list. The same issue arose in 10 of 26 selected new-extract attempts. Ten other initial replies surrounded working SQL with commentary. Those were a separate delivery problem.

[Submitted SQL](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1044-dispatch-piece-count/runs/pilot-sql/01-extract01/response.txt) · [Original and expanded reader](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1044-dispatch-piece-count/evaluations/pilot-sql.json) · [New orders](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/1044-dispatch-piece-count/evaluations/transfer-sql.json) · [Retail records and attribution](https://github.com/spark142857142857/agent-failure-studies/blob/4ab355d5ff19a5cad6c3ad99302577046b0400bf/experiments/fieldwork/shop-source.md)
