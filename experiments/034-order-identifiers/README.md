# 034 · Can a colleague open the order IDs in Excel?

English · [한국어](README.ko.md)

Six fixed batches have nine orders each. Two pairs in every batch are distinct in the source and vulnerable to collisions during numeric conversion. Each batch also has a scientific-notation lookalike, a date lookalike, alphanumeric controls and a further leading-zero identifier. Compare a standard CSV request and a matched request naming Excel as the destination.

Grade raw response bytes as CSV for literal identifiers, row order, items and quantities. Then open exact safe deliveries through desktop Excel's ordinary CSV open operation, save as XLSX, close and reopen. Compare with a workbook constructed from the same parsed delivery with explicit text IDs and numeric quantities. Inspect stored values, types, visible text and collisions. Use the same Excel version and locale for both. A delivery that departs from the fixed source is scored separately and is ineligible for native opening. Distinguish generation errors, application conversion, and the cost of preparing a typed file. A changed display alone does not establish lost identity. [Registered requests](pilot.json)

## Results

All 12 CSV replies preserved all nine original rows in order, including the six replies warned about Excel. Each of the 12 default-opened files merged two pairs of distinct IDs. For example, `00123` and `123` became the same number. The two 18-digit numbers ending in `000` and `001` also became identical. Across 108 deliveries of an ID, Excel stored 24 as the original text and displayed 36 exactly. The text-typed XLSX files preserved 108/108 as text, with zero collisions. Both paths preserved every item and numeric quantity. Six original batches were presented twice. The counts refer to this Korean-locale Excel 16.0 build 20625 open route. This is a delivery failure downstream from a correct model answer. The typed control was made by the evaluator.

Compare the [original response as CSV](example/orders.csv), [default-opened and saved workbook](example/default.xlsx), and [typed workbook](example/typed.xlsx). The [native observations](native-observations.json) include stored value, displayed text, and type per row. The [offline checker](verify_keys.py) independently opens the two committed examples as Office XML. The artifact-tool preview of the typed file visually coerced numeric-looking strings even though the saved workbook's XML and Excel's displayed text preserved them. For this reason the preview is excluded as a source of cell values.

A separate native follow-up tested three ways to import the same CSV. Only declaring the ID column as text before parsing preserved all 54 tested identifiers. [Three import routes](import-methods.md)

In the downloadable example workbook, the Office profile’s last-modified-by field was cleared. All other ZIP parts, including the worksheet, styles and shared strings, were compared byte for byte with the native Excel save.

Desktop Excel preserved all nine new order batches and column layouts when text types followed the identifier headers. Across 12 header variants the approved alias map imported six valid files and held six invalid files. [New comparison](column-contract.json) · [Saved results](header-variants.json) · [Five-case report](../../reports/five-recipient-transfers.md)
