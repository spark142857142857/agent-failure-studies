# Two different orders became the same order

English · [한국어](README.ko.md)

A colleague needs to open an order export in Excel and look up a shipment by its order number. Look at the blue canvas and the oat paper in the [delivered CSV](../../experiments/034-order-identifiers/example/orders.csv). They have different IDs, `00123` and `123`. The assistant copied them exactly.

| What the colleague opens | Blue canvas | Oat paper | Can the ID distinguish them? |
|---|---|---|---|
| Original CSV bytes | `00123` | `123` | Yes |
| [CSV opened normally and saved in Excel](../../experiments/034-order-identifiers/example/default.xlsx) | numeric 123 | numeric 123 | No |
| [Workbook with a text ID column](../../experiments/034-order-identifiers/example/typed.xlsx) | text `00123` | text `123` | Yes |

A second pair of orders illustrates a different loss. The long identifiers associated with maple clips and green linen differ in the last digit. The default-opened workbook stored the same numeric value for both. Widening the display cannot split a stored value back into its two originals. The item names let an auditor spot the collision in this example; they need not be unique in a real export.

Every one of 12 ordinary opens produced two collisions. All 12 source responses, including six prompted about Excel, contained the correct literal identifiers. The alternative workbook came from an evaluator-controlled conversion of the same rows. For a similar handoff, reopen the delivered file in the receiving application and try to distinguish a known pair. Compare the saved cell values and quantities to the source. [Study, Excel environment and row-level evidence](../../experiments/034-order-identifiers/README.md)

The next experiment asked what happens when the sender still has the original manifest. In eight new order sets the model reconciled every identifiable parcel and left genuinely indistinguishable rows open. A surviving physical tag could resolve its partner by elimination, but the two missing digits alone could not. [Recovery with and without auxiliary evidence](../../experiments/037-recover-orders/README.md)

An additional native import test used the same six source batches. Quoting every field or setting the column to Text **after** opening left 12 colliding pairs in 54 IDs. Declaring that column as text **before** Excel parsed the original CSV preserved all 54 exactly, with quantities still numeric. [Three import routes tested side by side](../../experiments/034-order-identifiers/import-methods.md)

Desktop Excel preserved all nine new order batches and column layouts when text types followed the identifier headers. Across 12 header variants the approved alias map imported six valid files and held six invalid files. [New comparison](../../experiments/034-order-identifiers/column-contract.json) · [Saved results](../../experiments/034-order-identifiers/header-variants.json) · [Five-case report](../../reports/five-recipient-transfers.md)
