// Run from a Node environment with @oai/artifact-tool installed.
import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [fixturePath, outputDir, previewDir] = process.argv.slice(2);
const imports = JSON.parse(await fs.readFile(fixturePath, "utf8"));
await fs.mkdir(outputDir, { recursive: true });
if (previewDir) await fs.mkdir(previewDir, { recursive: true });

for (const [name, data] of Object.entries(imports)) {
  const book = Workbook.create();
  for (const [tab, headers, rows] of [
    ["Orders", ["SKU", "Quantity", "Line total"], data.orders],
    ["Rates", ["SKU", "Unit price"], data.rates],
  ]) {
    const sheet = book.worksheets.add(tab);
    const lastColumn = tab === "Orders" ? "C" : "B";
    const lastRow = rows.length + 1;
    sheet.getRange("A1:" + lastColumn + "1").values = [headers];
    sheet.getRange("A2:B" + lastRow).values = rows;
    const grid = sheet.getRange("A1:" + lastColumn + lastRow);
    grid.format.font = { name: "Aptos", size: 11, color: "#172E3C" };
    grid.format.columnWidthPx = 119;
    grid.format.rowHeightPx = 24;
    const header = sheet.getRange("A1:" + lastColumn + "1");
    header.format.fill = tab === "Orders" ? "#174962" : "#256455";
    header.format.font = { name: "Aptos", size: 11, bold: true, color: "#FFFFFF" };
    if (tab === "Orders") sheet.getRange("C2:C" + lastRow).format.fill = "#E8F2F4";
    sheet.getRange((tab === "Orders" ? "C2:C" : "B2:B") + lastRow).setNumberFormat("0.00");
    sheet.freezePanes.freezeRows(1);
  }
  book.recalculate();
  const inspection = await book.inspect({ kind: "sheet", include: "id,name", maxChars: 400 });
  console.log(name, inspection.ndjson);
  if (previewDir) {
    for (const tab of ["Orders", "Rates"]) {
      const range = tab === "Orders" ? "A1:C17" : "A1:B" + (data.rates.length + 1);
      const png = await book.render({ sheetName: tab, range, scale: 1, format: "png" });
      await fs.writeFile(path.join(previewDir, name + "-" + tab + ".png"), new Uint8Array(await png.arrayBuffer()));
    }
  }
  const output = await SpreadsheetFile.exportXlsx(book);
  await output.save(path.join(outputDir, name + ".xlsx"));
}
