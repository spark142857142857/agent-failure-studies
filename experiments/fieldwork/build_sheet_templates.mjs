// Run with Node and @oai/artifact-tool. Build one blank recipient per table schema.
import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";
const [root, preview] = process.argv.slice(2);
for (const dir of (await fs.readdir(root)).filter(s => /^107[2-9]-/.test(s))) {
  const plan = JSON.parse(await fs.readFile(path.join(root,dir,"pilot.json"),"utf8"));
  const expected = Object.values(plan.cases)[0].expected;
  const book = Workbook.create();
  const summary = book.worksheets.add("Summary");
  summary.getRange("A1:B5").values = [["Desk worksheet",""],["Result",null],["",""],["Selection",null],["Second input",null]];
  const ledger = book.worksheets.add("Ledger");
  const end = String.fromCharCode(64+expected.headers.length);
  if(expected.headers[0]==="SKU"){
    ledger.getRange("A2:A32").setNumberFormat("@");
    summary.getRange("B4").setNumberFormat("@");
  }
  ledger.getRange("A1:"+end+"1").values=[expected.headers];
  ledger.getRange("A2:"+end+(1+expected.base.rows.length)).values=expected.base.rows;
  summary.getRange("B4:B5").values=[[expected.base.parameter || null],[expected.base.second_parameter || null]];
  ledger.tables.add("A1:"+end+(1+expected.base.rows.length),true,"Jobs");
  for (const sheet of [summary,ledger]) {
    const h=sheet.getRange(sheet===summary ? "A1:B1" : "A1:"+end+"1");
    h.format.fill="#203950";h.format.font={bold:true,color:"#FFFFFF"};
    sheet.getRange("A1:D12").format.columnWidth=19;
  }
  const out=await SpreadsheetFile.exportXlsx(book);
  await out.save(path.join(root,dir,"template.xlsx"));
  if(preview){
    for (const [sheetName,range] of [["Summary","A1:B5"],["Ledger","A1:"+end+(expected.base.rows.length+1)]]){
      const png=await book.render({sheetName,range,scale:1,format:"png"});
      await fs.writeFile(path.join(preview,dir+"-"+sheetName+".png"),new Uint8Array(await png.arrayBuffer()));
    }
  }
}
