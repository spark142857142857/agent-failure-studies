# A checkout report returned 180 once its reader accepted TRIM

[한국어](README.ko.md) · [Case index](../README.md)

The shop supplied a SQLite table and asked for the quantity of goods excluding postage. The submitted report summed the quantity column and trimmed stock codes before comparing them. The experimental reader rejected the TRIM function and recorded that no number had arrived. With ordinary read-only functions enabled, the unchanged statement returned the expected 180.

Across 72 initial queries, 16 correct reports were rejected solely by the reader's function list. The same issue arose in 10 of 26 selected new-extract attempts. Ten other initial replies surrounded working SQL with commentary. Those were a separate delivery problem.

[Submitted SQL](../../experiments/1044-dispatch-piece-count/runs/pilot-sql/01-extract01/response.txt) · [Original and expanded reader](../../experiments/1044-dispatch-piece-count/evaluations/pilot-sql.json) · [New orders](../../experiments/1044-dispatch-piece-count/evaluations/transfer-sql.json) · [Retail records and attribution](../../experiments/fieldwork/shop-source.md)
