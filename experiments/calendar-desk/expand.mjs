// Expand VEVENTs with a second calendar implementation. Register IANA data explicitly for TZID references.
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
const [library, zoneFile, calendar, minimum, maximum] = process.argv.slice(2);
const { default: ICAL } = await import(pathToFileURL(library).href);
const localZone = new ICAL.Component(ICAL.parse(fs.readFileSync(zoneFile, 'utf8'))).getFirstSubcomponent('vtimezone');
ICAL.TimezoneService.register(new ICAL.Timezone(localZone));
const root = new ICAL.Component(ICAL.parse(fs.readFileSync(calendar, 'utf8')));
for (const tz of root.getAllSubcomponents('vtimezone')) ICAL.TimezoneService.register(new ICAL.Timezone(tz));
const byUid = new Map();
for (const component of root.getAllSubcomponents('vevent')) {
  const event = new ICAL.Event(component);
  if (!byUid.has(event.uid)) byUid.set(event.uid, []);
  byUid.get(event.uid).push(event);
}
const start = Number(minimum), end = Number(maximum), windows = [];
function epoch(time) {
  if (time.zone === ICAL.Timezone.localTimezone) {
    const asLocal = time.clone();
    asLocal.zone = ICAL.TimezoneService.get('America/New_York');
    return asLocal.toUnixTime();
  }
  return time.toUnixTime();
}
for (const events of byUid.values()) {
  const masters = events.filter(e => !e.isRecurrenceException());
  if (masters.length !== 1) throw new Error('Ambiguous event series under a single UID');
  const event = masters[0];
  if (event.component.getFirstPropertyValue('status') === 'CANCELLED') continue;
  for (const ex of events.filter(e => e.isRecurrenceException())) event.relateException(ex);
  const it = event.iterator();
  for (let i = 0; i < 3000; i++) {
    const when = it.next();
    if (!when || epoch(when) >= end) break;
    const occurrence = event.getOccurrenceDetails(when);
    if (occurrence.item.component.getFirstPropertyValue('status') !== 'CANCELLED' && epoch(occurrence.endDate) > start)
      windows.push([epoch(occurrence.startDate), epoch(occurrence.endDate)]);
    if (i === 2999) throw new Error('Unsupported recurrence volume');
  }
}
process.stdout.write(JSON.stringify(windows.sort((a,b) => a[0] - b[0] || a[1] - b[1])));
