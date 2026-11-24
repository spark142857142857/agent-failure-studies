import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [manifest, dest] = process.argv.slice(2);
const inputs = JSON.parse(await fs.readFile(manifest, "utf8"));
await fs.mkdir(dest, { recursive: true });
for (const {run, rows, eligible} of inputs) {
  if (!eligible) continue;
  const book = Workbook.create();
  const sheet = book.worksheets.add("Orders");
  const last = rows.length;
  sheet.getRange("A1:C1").values = [rows[0]];
  sheet.getRange("A2:A" + last).setNumberFormat("@");
  sheet.getRange("A2:C" + last).values = rows.slice(1).map(([id,item,q]) => [id,item,Number(q)]);
  sheet.getRange("A1:C" + last).format.rowHeightPx = 24;
  sheet.getRange("A1:A" + last).format.columnWidthPx = 205;
  sheet.getRange("B1:B" + last).format.columnWidthPx = 150;
  sheet.getRange("C1:C" + last).format.columnWidthPx = 92;
  const headers = sheet.getRange("A1:C1");
  headers.format.fill = "#234B55";
  headers.format.font = {name:"Aptos",bold:true,color:"#FFFFFF"};
  const output = await SpreadsheetFile.exportXlsx(book);
  await output.save(path.join(dest,run+".xlsx"));
  if (inputs.find(x => x.eligible)?.run === run) {
    const png = await book.render({sheetName:"Orders",range:"A1:C"+last,scale:1,format:"png"});
    await fs.writeFile(path.join(dest,"preview.png"),new Uint8Array(await png.arrayBuffer()));
  }
}
