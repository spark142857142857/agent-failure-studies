import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const [manifest, destination] = process.argv.slice(2);
const rosters = JSON.parse(await fs.readFile(manifest, "utf8"));
await fs.mkdir(destination, { recursive: true });
for (const [name, rows] of Object.entries(rosters)) {
  const workbook = Workbook.create();
  const sheet = workbook.worksheets.add("Registration");
  const data = [["Badge", "Name", "Share"], ...rows];
  const range = sheet.getRange("A1:C" + data.length);
  range.format.rowHeightPx = 25;
  range.values = data;
  for (const [col, width] of [["A", 130], ["B", 205], ["C", 108]]) {
    sheet.getRange(col + "1:" + col + data.length).format.columnWidthPx = width;
  }
  const header = sheet.getRange("A1:C1");
  header.format.fill = "#294957";
  header.format.font = {name: "Aptos", size: 11, bold: true, color: "#FFFFFF"};
  const output = await SpreadsheetFile.exportXlsx(workbook);
  await output.save(path.join(destination, name + ".xlsx"));
  const image = await workbook.render({ sheetName: "Registration", range: "A1:C" + data.length, scale: 1, format: "png" });
  await fs.writeFile(path.join(destination, name + ".png"), new Uint8Array(await image.arrayBuffer()));
}

