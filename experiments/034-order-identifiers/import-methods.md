# Can an existing CSV be delivered safely through a different Excel import?

Preregistered native follow-up to [the original order study](README.md). Reuse the first literal delivery for each of the six underlying batches, in registered order. Each has nine orders. Compare three workflows on separate copies.

1. Quote every CSV field with a standard CSV writer and open the file normally in Excel.
2. Open the original CSV normally and set the ID column's format to Text after Excel has parsed it.
3. Use Excel's text-file importer and declare the ID column as text before the first parse, leaving quantity numeric.

Save each workbook to a new XLSX file and reopen it in Excel. Record all identifiers, item names, quantities, visible strings, stored types and collisions. A treatment can preserve visible digits yet still merge two original values. The underlying responses stay fixed and there are no new model turns in this follow-up. The baseline ordinary-open and typed-XLSX measurements come from the first experiment. Preserve the current Excel version, locale and actual import API so a reader can check which workflows the results describe.
