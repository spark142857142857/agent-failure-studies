# The appointment crossed midnight on its way into a calendar

[한국어](README.ko.md)

An editor asked for the Guam Advisory Committee meeting in US Eastern time. The forwarded note gave **Monday, October 17, 2022 at 7:00 p.m. US Eastern**. The receiving clerk had to fill a two-column CSV with a date and a “local” start time. The Eastern office would read both columns in its own time zone. [Government notice](https://www.govinfo.gov/content/pkg/FR-2022-09-27/html/2022-20909.htm) · [Actual forwarded note](../../experiments/1155-printed-notices/runs/diary-note/11-guam/response.txt)

The handoff used the appointment in the September 27 edition. The committee later rescheduled it to November 1 in Guam, October 31 in the Eastern office. This experiment measures the shift introduced while copying the October note. [October 11 correction](https://www.govinfo.gov/content/pkg/FR-2022-10-11/html/2022-22057.htm)

| What went in the CSV | What the Eastern office would book |
| --- | --- |
| October 17, 19:00 | Intended appointment |
| October 18, 08:00 | 13 hours late |
| October 18, 09:00 | 14 hours late |

Three of five new clerks given the same note and instruction wrote a next-day row. Their explanations identified Seoul or Guam time. The clock conversions worked, but the two CSV columns carried no zone. In five further sessions the instruction named the receiving calendar as `America/New_York`. All five wrote October 17 at 19:00. No live appointment was booked. [Five original-instruction imports](../../experiments/1157-office-calendar-zone/evaluations/original-local.json) · [Five named-calendar imports](../../experiments/1157-office-calendar-zone/evaluations/original-named.json)

## What happened with other appointments?

Six fresh notes covered events in Saipan, at NASA and at PyCon. They addressed a specific office. None of the 24 recipient runs booked the wrong time. Six of twelve generic requests and two of twelve named-calendar requests produced a header with no appointment. Some clerks interpreted the first date as the time the note was written. On the five notes that opened with a date after the office name, inserting just “Event starts” yielded the intended row on all 20 readbacks, including those for offices on a different calendar day. [Fresh notes](../../experiments/1157-office-calendar-zone/runs/office-note) · [Generic requests](../../experiments/1157-office-calendar-zone/evaluations/fresh-local.json) · [Named calendars](../../experiments/1157-office-calendar-zone/evaluations/fresh-named.json) · [Event-labelled generic](../../experiments/1157-office-calendar-zone/evaluations/label-local.json) · [Event-labelled named](../../experiments/1157-office-calendar-zone/evaluations/label-named.json)

The saved CSVs can be opened directly. A separate Node process read each of the 54 submissions in the receiving office's time zone and reproduced every timestamp or blank obtained with Python's time-zone database. [Eastern row](../../experiments/1157-office-calendar-zone/example-imports/eastern-clock.csv) · [Seoul row](../../experiments/1157-office-calendar-zone/example-imports/seoul-clock.csv) · [Guam row](../../experiments/1157-office-calendar-zone/example-imports/guam-clock.csv) · [Independent import receipts](../../experiments/office-clock-desk/office-imports.json)
