// Expand the actual collected calendars using ICAL.js without a calendar service.
const fs = require("node:fs");
const path = require("node:path");
const ICAL = require(path.join(process.argv[2], "node_modules", "ical.js", "dist", "ical.es5.cjs"));

function row(component, start, end) {
  return [component.getFirstPropertyValue("uid"), component.getFirstPropertyValue("summary"),
    start.toICALString(), end.toICALString(), component.getFirstPropertyValue("location")];
}

function agenda(text) {
  const calendar = new ICAL.Component(ICAL.parse(text));
  if (calendar.name !== "vcalendar") throw Error("Expected one VCALENDAR");
  const events = calendar.getAllSubcomponents("vevent");
  const masters = events.filter(c => !c.hasProperty("recurrence-id"));
  const exceptions = events.filter(c => c.hasProperty("recurrence-id"));
  const rows = [];
  for (const comp of masters) {
    const series = new ICAL.Event(comp, {exceptions: []});
    for (const item of exceptions.filter(c => c.getFirstPropertyValue("uid") === series.uid)) {
      series.relateException(new ICAL.Event(item));
    }
    const iterator = series.iterator();
    let steps = 0;
    while (true) {
      const next = iterator.next();
      if (!next || next.year > 2025) break;
      if (++steps > 1000) throw Error("Output has more than 1000 occurrences in the test year");
      const seen = series.getOccurrenceDetails(next);
      const item = seen.item.component;
      if (String(item.getFirstPropertyValue("status")).toUpperCase() === "CANCELLED") continue;
      if (seen.startDate.year === 2025) rows.push(row(item, seen.startDate, seen.endDate));
    }
  }
  return rows;
}

const inputs = JSON.parse(fs.readFileSync(0, "utf8"));
const out = {};
for (const [key,text] of Object.entries(inputs)) {
  try { out[key] = {rows: agenda(text)}; }
  catch (error) { out[key] = {error: String(error.message)}; }
}
process.stdout.write(JSON.stringify(out));
