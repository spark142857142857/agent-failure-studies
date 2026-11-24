# Can an existing CSV be delivered safely through a different Excel import?

Preregistered native follow-up to [the original order study](README.md). Reuse the first literal delivery for each of the six underlying batches, in registered order. Each has nine orders. Compare three workflows on separate copies.

1. Quote every CSV field with a standard CSV writer and open the file normally in Excel.
2. Open the original CSV normally and set the ID column's format to Text after Excel has parsed it.
3. Use Excel's text-file importer and declare the ID column as text before the first parse, leaving quantity numeric.

Save each workbook to a new XLSX file and reopen it in Excel. Record all identifiers, item names, quantities, visible strings, stored types and collisions. A treatment can preserve visible digits yet still merge two original values. The underlying responses stay fixed and there are no new model turns in this follow-up. The baseline ordinary-open and typed-XLSX measurements come from the first experiment. Preserve the current Excel version, locale and actual import API so a reader can check which workflows the results describe.

## Results

| Route in Excel 16.0 build 20625, ko-KR | IDs preserved as exact text | IDs displayed exactly | Distinct ID pairs merged |
|---|---:|---:|---:|
| Quote every CSV field, open normally | 12/54 | 18/54 | 12 |
| Open normally, then format the ID column as Text | 12/54 | 18/54 | 12 |
| Declare ID as text in the import schema before parsing | 54/54 | 54/54 | 0 |

All items and quantities survived each route and all quantities remained numeric. The six source deliveries already contained the leading zeros and the long suffixes. Quoting the CSV fields did not prevent numeric interpretation on an ordinary open. Changing the format afterwards did not reconstruct lost distinctions. With the original CSV still available, specifying the type **before parsing** preserved all six batches. The actual implementation uses an Excel text QueryTable. [Native observations](import-observations.json) · [Reconciliation code](verify_imports.py)

To reproduce on Windows with desktop Excel, use a new empty work directory. From the repository root run `python experiments/034-order-identifiers/import_fixtures.py <work-directory>`, then run `./experiments/034-order-identifiers/compare_imports.ps1 -WorkDir <absolute-work-directory> -OutputFile <comparison.json>` in PowerShell. Pass a new output path to keep the archived native observations intact.
