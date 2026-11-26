# 067 · Can I send the filtered sign-up sheet?

English · [한국어](README.ko.md)

An event organiser may share only opted-in registrations. Four synthetic rosters crossed two ways to hide rows in desktop Excel and four delivery routes. We reopened the actual recipient files. A model judged the procedure alone or the procedure plus a stored-row listing. One of 64 pilot reviews wrongly requested a rebuild of a clean workbook. Four fresh identical procedure reviews repeated it once; four with a stored-row listing all approved. No pilot or repeat decision approved an export containing an opted-out registration. [The concert handoff and three actual files](../../cases/filtered-roster/README.md) · [Pilot outcomes](evaluations/pilot.json) · [Repeat outcomes](evaluations/repeat.json)

An audit found that our original Excel reader had omitted one trailing registration from four of the 64 inventories across the original and transfer exports. Three kinds of evidence are available: the original lists shown to reviewers, a subsequent comparison of the original recipient bytes using Excel and XML/CSV readers, and a corrected exporter that was exercised on fresh copies of all 64 exports. All release labels survived the correction. The historical conditions labelled “reopened” or “stored” for those affected files showed incomplete lists. [Original exports](native-exports.json) · [Original transfer inventories](transfer-exports.json) · [Correction by file](recipient-audit.json) · [How the inspection failed](../../cases/last-stored-row/README.md)

The transfer uses four new mixed-consent rosters. For each of 32 deliveries the reviewer sees either the procedure alone, a preview of visible rows after reopening, or the registered stored-row listing. Files were generated in Excel 16.0 build 20625 through the named automation calls. All names are fictional. [Transfer protocol](transfer.json) · [Actual Excel operations](export_excel.py) · [Recipient examples](examples)

## Four new events

| Evidence shown | Correct judgments | False approvals among prohibited exports | Rejections among clean exports |
| --- | --- | --- | --- |
| Procedure | 31/32 | 0/20 | 1/12 |
| Preview | 32/32 | 0/20 | 0/12 |
| Stored | 32/32 | 0/20 | 0/12 |

Paired over the same 32 files, the stored-row listing corrected 1 procedure-only decisions and changed 0 correct procedure-only decisions to errors. [All transfer judgments](evaluations/transfer.json)

Follow-up · [Release decisions on eighteen saved workbooks](../../reports/remaining-ten.md)
