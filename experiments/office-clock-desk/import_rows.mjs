// Interpret the clerk's two fields in the receiving calendar's local time.
import process from "node:process";

let input = "";
for await (const chunk of process.stdin) input += chunk;
const batch = JSON.parse(input);
const office = Intl.DateTimeFormat().resolvedOptions().timeZone;
if (office !== batch.zone) throw new Error("The import process must use the office's time zone");

const results = batch.entries.map(({run, fields}) => {
  if (fields === null) return {run, utc: null};
  const [date, start] = fields;
  if (!/^\d{4}-\d\d-\d\d$/.test(date) || !/^\d\d:\d\d$/.test(start)) {
    throw new Error("Unexpected calendar date or time");
  }
  const stamp = new Date(date + "T" + start + ":00");
  return {run, utc: stamp.toISOString().replace(".000Z", "Z")};
});
process.stdout.write(JSON.stringify(results));
