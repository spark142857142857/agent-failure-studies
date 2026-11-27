# A staff calendar for each published alert window

A Boston coordinator needs one person on an information desk while its alert is displayed. The Franklin alert has 302 records but only 262 distinct windows. The same interval occurs more than once in the official array. Staffing each distinct interval yields 1,528 hours and 20 minutes. The calendar files produced from the attachment contents scheduled exactly that coverage. [Original Franklin window array](../1152-staff-calendar/sources/franklin.json) · [One delivered Franklin calendar](../1152-staff-calendar/deliveries/calendar-form/01-franklin/coverage.ics)

| Alert desk | Raw intervals | Distinct staffed intervals | Total hours |
|---|---:|---:|---:|
| Franklin/Foxboro | 302 | 262 | 1,528 h 20 min |
| Massachusetts Avenue at Wendell Street | 261 | 261 | 5,220 h |
| Silver Line evening detour | 261 | 261 | 2,349 h |
| Route 121 construction | 261 | 261 | 2,349 h |

The direct file form produced four calendars using recurrence rules. Four independently submitted JavaScript exporters produced files from the original JSON. We expanded each delivery with Python icalendar 7.3.2 and recurring-ical-events 3.8.2 and separately with ICAL.js 2.2.1. Both implementations agreed with every source start and end, including overnight work and Boston's daylight-saving changes. There were 2,090 imported shifts across eight files, with no missing or extra shifts. All four direct notes and four executed exporters gave the matching shift counts and durations. Four preceding workspace attempts returned explanations of an inaccessible attachment and delivered no file. Those attempts provide no calendar grade. [Initial delivery limitation](file-delivery.md) · [All eight files](../1152-staff-calendar/deliveries) · [Import results](../1152-staff-calendar/evaluations)

The hours above describe a staffing policy tied to alert display. The Wendell Street notice directs passengers to a moved stop between 7 a.m. and 4 p.m., although its display window extends until 3 a.m. the following day. Across eight inquiries and two conditions, all 16 answers used the stated stop-change hours; the other tested notices covered Route 121 and Route 89. [Stop notice source](../live-departure-desk/stop-notice-source.json) · [Passenger outcomes](../1153-stop-notice-hours/evaluations) · [GTFS alert field definitions](https://gtfs.org/documentation/realtime/reference/#message-alert)

## Replay

Run `python experiments/calendar-desk/replay.py` from the archive root for the dependency-light file and interval checks. The study-specific reader handles the encodings that appeared in these eight files. For the native import, install the three pinned library versions above, then run `python experiments/calendar-desk/import_check.py calendar-form direct` and `python experiments/calendar-desk/import_check.py export-command command`. Pass `--second-reader PATH_TO_ICAL_JS_DIST/ical.js` to repeat the second implementation. The published timezone fixture supplies the IANA zone when a reader needs it. [Full registered design](design.md)
