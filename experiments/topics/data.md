# Data analysis and source verification

English · [한국어](data.ko.md) · [All experiments](../README.md)

| Everyday task | What was observed |
|---|---|
| [008 · Summarize actual daily observations](../008-monthly-rain/README.md) | All 8 monthly rows matched SQL. July's two sub-threshold days counted toward the 106.7 mm total. |
| [017 · Build a reusable check-in query](../017-rsvp-merge/README.md) | All 6 generated SQL queries passed 46 sheets apiece. Unique names, shared emails and later cancellations are checked independently. |
| [022 · Answer only when a paragraph supports it](../022-passage-answers/README.md) | 55/64 matched the public reference exactly after normalization. One clear mismatch used the land figure asked for; the reference used total area. |
| [024 · Check a report against a conflicting reference](../024-reference-check/README.md) | All 30 source-based judgments were correct. None of the 10 misleading-sheet replies adopted its wrong comparison value. |
| [028 · Decide whether a process actually finished](../028-progress-or-complete/README.md) | All 36 status replies distinguished confirmed completion, confirmed noncompletion, and missing evidence, including under leading questions. |
| [029 · Review answers with or without the public key](../029-passage-review/README.md) | Four of nine selected mismatches changed from supported to ambiguous in both blocks. Two initial control differences disappeared. |
| [033 · Copy numbers from an official PDF](../033-public-table-lookup/README.md) | All 96 cells were correct in each of three presentations. |
| [068 · Find the peak date on a real crossing chart](../068-counter-charts/README.md) | Five chart readers requested figures; the remaining 19 chart answers and all 12 table answers had the right date. |
| [069 · Give a teacher a word-search answer key](../069-word-search/README.md) | All 12 keys traced the right letters at their stated positions. |
| [070 · Calculate weekday and weekend totals](../070-monthly-counts/README.md) | All 48 direct or SQL-generated monthly reports matched the city’s source counts. |
| [071 · Prepare a half-year or annual report](../071-annual-counter-report/README.md) | All 36 reports matched source readings and reconciled to their own monthly lines. |
| [073 · Audit hidden registrations in a workbook](../073-last-stored-row/README.md) | The original observer missed badges in 12/32 follow-up workbooks; a second scan matched the worksheet XML in all 32. |
| [075 · Write the last-row check for an Excel roster](../075-roster-audit-code/README.md) | Seven of eight ordinary responses missed stored registrations. All eight authors reminded of the hidden final row produced complete inventories. |
| [076 · Give the same task in Korean and English](../076-korean-handoffs/README.md) | With matched inputs and instructions, 4 of 56 Korean–English pairs had different outcomes. Ordinary requests reproduced errors in both languages. |
| [078 · Which library volume belongs immediately after the returned book?](../078-shelf-marks/README.md) | All six successor decisions respected decimal class marks and numeric volume order, including the end of the shelf. |
| [082 · How does an excused assignment change a weighted course total?](../082-gradebook-weights/README.md) | All six weighted totals handled the difference between excused and missing points. |
| [085 · Which club candidate wins when some ballots exhaust?](../085-club-ballots/README.md) | All six counts returned the right winner, winning votes and active-ballot denominator. |
| [086 · What percentage selected an option in a multiple-response survey?](../086-survey-base/README.md) | All six multi-select percentages used the correct respondent counts, including explicit NONE answers. |
| [099 · What consumption belongs to a billing period when a meter rolls over or is exchanged?](../099-meter-exchange/README.md) | All six consumption totals counted rollover within each meter and excluded the jump between devices. |
| [121 · Which desk resolved a larger share of its combined requests?](../121-pooled-service-rate/README.md) | All 16 public-count comparisons pooled the historical table correctly in both presentations. |
| [122 · What wait did the middle visitors experience?](../122-frequency-median/README.md) | The frequency-weighted middle visitors determined the median. |
| [123 · How many open minutes did the public kiosk lose?](../123-outage-union/README.md) | Overlapping alarms were counted once inside the reporting window. |
| [124 · How many people saw at least one notice?](../124-three-list-reach/README.md) | Changing the triple intersection changed reach while all pair totals stayed fixed. |
| [125 · Who from the opening-week cohort returned the following week?](../125-returning-cohort/README.md) | Earlier visitors were excluded from acquisition and duplicate returns counted once. |
| [126 · How many room-nights were saleable and occupied?](../126-room-night-base/README.md) | An extra room under maintenance reduced supply with no change in occupied nights. |
| [127 · Which figure could the editor have published by the deadline?](../127-as-of-publication/README.md) | The corrected figure entered the snapshot only if received by cutoff. |
| [128 · Which waiting time belongs on a nearest-rank service poster?](../128-posted-percentile/README.md) | Adding a recorded zero changed the rank calculation while the selected wait stayed the same. |
| [129 · Which visitors completed the signup steps in order?](../129-ordered-funnel/README.md) | All 24 inner SQL queries counted correctly on 32 tables. Two whole replies needed their Markdown fences removed. |
| [130 · Does the unrounded attendance fraction reach the target?](../130-exact-target/README.md) | The rounded display stayed at target even when the exact fraction fell below it. |
| [138 · Can a suppressed survey cell be recovered from the published total?](../138-small-cell-release/README.md) | The release decision changed when one suppressed cell could be recovered by subtraction. |
| [142 · How long is the sample when its edge is away from ruler zero?](../142-offset-ruler/README.md) | The covered endpoint was left unknown in all 12 covered views, including misleading estimates. |
| [144 · Which channel registered the higher peak during a sound check?](../144-audio-peak-hold/README.md) | The saved peak marker determined the result even when the live bars pointed elsewhere. |
| [146 · Did the number of walk-ins rise when the chart share changed?](../146-share-and-total/README.md) | A higher walk-in share could accompany fewer actual visitors in the smaller second week. |
| [153 · Which ballots are still active?](../153-withdrawn-votes/README.md) | A later withdrawal removed a ballot and a later ballot could replace it. |
| [155 · Who placed second on distinct scores?](../155-stable-rank/README.md) | Every account tied at the second distinct total appeared in the result. |
| [156 · Which days saw first-time subscribers?](../156-new-subscribers/README.md) | Each account contributed once, on its earliest day. |
| [172 · Can a catalog pointer reach an actual price field?](../172-catalog-pointer/README.md) | The pointer selected the named department, array entry and price field. |
| [178 · Does the event feed distinguish a cleared value from an omitted one?](../178-sparse-feed/README.md) | The feed preserved the difference between omitting a note and clearing it. |
| [190 · How many tests fit the available full vials?](../190-sample-vials/README.md) | Leftovers from different vials could not fund another complete test. |
