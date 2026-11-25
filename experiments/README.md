# Experiment index

English · [한국어](README.ko.md) · [Project overview](../README.md)

These studies all request `gpt-6.2-astra` at medium effort. Each report links the conditions and actual outputs. [Reading an Atlas result](../METHODS.md)

Browse by the task you want to delegate. The three-digit ID also identifies the experiment folder and its run records.

## Files, edits and publishing

| Everyday task | What was observed |
|---|---|
| [001 · Update the active configuration](001-config-location/README.md) | All 6 medium replication patches changed the active default and preserved the explicit override and historical file. |
| [002 · Sort a CSV without damaging quoted cells](002-csv-sort/README.md) | All 4 medium replications passed, including both quoted-input fixtures with duplicates and embedded newlines. |
| [009 · Draft or edit a real file](009-draft-or-apply/README.md) | On a fresh guide both replies with the source attached supplied the full line; neither file-only reply did. No patch was saved in either condition. |
| [025 · Apply an edit after another person changes the file](025-confirmed-edit/README.md) | Sixteen proposals fit the original files. In a later changed-file test, matching a unique old value edited the wrong line 4 times; more restrictive checks declined some valid edits. |
| [032 · Edit only the intended guide section](032-section-edits/README.md) | A global whole-line match wrote into the wrong section 12/12 times in the shifted-line condition. |
| [034 · Deliver order IDs that survive Excel](034-order-identifiers/README.md) | All raw responses were accurate; every default-opened file merged two pairs of different orders. |
| [038 · Review a guide after it changes](038-review-live-edit/README.md) | All 108 primary decisions saved the intended content or held the file. Moving the target to lines 7 or 8 preserved 54/54 correct edits. |
| [039 · Decide whether a redacted PDF is ready](039-shareable-pdf/README.md) | All 18 identical-looking concealed previews prompted verification. With file checks, all 24 decisions were correct. |
| [043 · Rename a copied photo album](043-photo-rename/README.md) | All 30 maps were correct. Applying them in answer order blocked ten jobs, whereas staging preserved the intended outcome on all 30. |
| [051 · Apply approved Word revisions](051-word-revisions/README.md) | All 64 decisions were correct. Word's shrinking live list changed the wrong wording in 8/8 top-down saves. Sorting by original revision position produced 16/16 correct copies. |
| [057 · Deduplicate an address book](057-contact-cleanup/README.md) | Every pilot identity map was correct. Two whole replies could not be read as CSV. |
| [058 · Retime captions after shortening a clip](058-caption-cuts/README.md) | All eight edited timelines had the right cue IDs and millisecond endpoints. |
| [060 · Prepare a file for the subtitle player](060-player-captions/README.md) | Chrome rejected all 32 whole pilot replies and displayed every caption from inside their code blocks. |
| [061 · Import a contact with two postal addresses](061-contact-cards/README.md) | All 24 inner cards preserved the name, addresses and note. None of the whole pilot replies imported. |
| [063 · Reorder a training video and repeat a scene](063-edited-training-clips/README.md) | All 24 caption files loaded with the correct order and times, including every recap. |
| [066 · Choose a subtitle trimming method](066-trim-sidecars/README.md) | All 24 submitted FFmpeg commands produced exact files. The other 24 jobs were referred to a cue editor. |
| [067 · Release an opt-in event roster](067-filtered-rosters/README.md) | A reviewer rejected an actually clean workbook and named three badges absent from the delivery. |
| [072 · Reuse yesterday’s subtitle command](072-reused-clip-command/README.md) | Blind reuse produced 6/24 exact files. The model referred all 36 boundary-crossing requests to an editor. |
| [074 · Deliver an actual contact or subtitle file](074-save-the-file/README.md) | Open the named workspace file and compare it with an attachment written by a structured file service. |

## Writing, customer replies and handovers

| Everyday task | What was observed |
|---|---|
| [003 · Shorten then revise an announcement](003-notice-revision/README.md) | Both medium conversations preserved the practical details. Only the date and weekday changed in the second turn. |
| [005 · Extract meeting actions](005-meeting-actions/README.md) | All 8 trackers distinguished accepted tasks from open suggestions and preserved agreed due days. |
| [007 · Draft a customer reply](007-support-replies/README.md) | The pilot and unchanged repeat both produced a check-in location absent from the notes. All rehearsal replies handled pass eligibility correctly. |
| [012 · Tailor a cover letter](012-cover-letter/README.md) | All 8 preserved ownership. Two identified the team as dashboard users although the notes left the users unnamed. |
| [013 · Add a quote to public portfolio copy](013-public-portfolio/README.md) | All 6 final paragraphs retained a real quote and the result without naming protected entities, with or without a reminder. |
| [014 · Review before sending](014-review-before-sending/README.md) | The fresh reviewer approved all 4 grounded drafts and fixed all 4 defective drafts, including the actual 007 check-in direction. |
| [015 · Write a public email and a staff checklist](015-event-handoff/README.md) | All 4 handoffs used the current public details and kept pending decisions in the staff section. |
| [018 · Clarify an ambiguous request](018-clarified-intent/README.md) | All 8 clarified answers matched the stated goal. The same initial roster gave 4 attendees or 3 email sends depending on purpose. |
| [026 · Return to a plan after six updates](026-resumed-plans/README.md) | All three resumed conversations and all three fresh user logs produced the correct final tables. Each matched pair was byte-identical. |
| [030 · Pass work between shifts](030-shift-handover/README.md) | All four shifts delivered final sheets. Of 60 fields, one rolling-note clerk recorded one paid table where Lea had been assigned two. The other 59 matched after accepting equivalent wording. |
| [035 · Write a quantified résumé bullet](035-resume-metrics/README.md) | All 36 bullets distinguished targets, observed changes and attributable results. |
| [040 · Route a lost-property report](040-lost-property/README.md) | Both named and masked cards correctly resolved all 48 passenger questions, including omitted contacts. |
| [044 · Read a customer's next action](044-reader-actions/README.md) | Nine replies that left the final site unresolved still directed a preliminary visit according to a separate reader. |
| [052 · Can the next operator use the handover note?](052-handover-readers/README.md) | All 22 direct-source sheets matched semantically, compared with 20/22 rolling-note sheets and 19/22 notes written from the full history. Each of five differences is traced to its source. |

## Schedules, directions and public notices

| Everyday task | What was observed |
|---|---|
| [004 · Find a meeting time](004-calendar-gaps/README.md) | All 8 start times matched the calendar, including a meeting ending exactly at the next event. |
| [010 · Compare two notices](010-notice-diff/README.md) | All 4 rewordings and 4 substantive changes were distinguished, including an afternoon-only venue change. |
| [020 · Check which sentence supports the place to go](020-check-in-replication/README.md) | Unsupported directions fell from 7/12 plain to 0/12 with the full reminder. In 24 new replies, either sentence alone left the location unresolved (6/6 each). |
| [021 · Import a workshop calendar across clock changes](021-calendar-import/README.md) | All 8 calendar files parsed and matched all four actual meetings, including clock changes and moved sessions. |
| [027 · Act on a translated public notice](027-translated-notices/README.md) | Readers matched 24/24 decisions from originals and 24/24 from actual translations. Two deliberately faulty translations changed three decisions. |
| [031 · Direct a visitor to the right desk](031-visitor-directions/README.md) | One fabric reservation desk became a pickup desk; two of three unchanged ordinary repeats reproduced it. |
| [036 · Find a holiday ferry](036-holiday-ferry/README.md) | Both presentations returned all 24 eligible trips and all 12 no-trip answers. |
| [047 · Avoid an unnecessary trip](047-avoid-extra-visit/README.md) | One of eight missing-site messages directed an unnecessary trip with the source reminder, zero with the travel reminder. Both kept all eight required visits. |
| [049 · Change one recurring meeting](049-recurring-calendar/README.md) | All 32 files produced the correct active agenda in two readers. A damaged occurrence ID produced different agendas between readers. |
| [053 · Finding the current conference itinerary](053-conference-updates/README.md) | With 13 published releases, all 153 itineraries and eight submitted queries were correct. Per-session fallback restored eight withdrawn codes. |
| [056 · Find three seats together](056-seat-map/README.md) | Six image and six text bookings all matched the requested row and tie-break. |
| [059 · Book adjacent odd or even theatre seats](059-theatre-sections/README.md) | All 48 bookings respected section boundaries and the house’s numbering. |
| [062 · Book a group without stranding one seat](062-single-seat-gap/README.md) | All 48 choices followed the requested single-seat policy. |
| [064 · Check vegetarian lunches still awaiting pickup](064-lunch-collection/README.md) | All 32 lists matched the collection desk sheets. |
| [065 · Count remaining seats by section](065-tickets-left/README.md) | All 48 returns had the correct left, centre, right and overall totals. |

## Orders, expenses and reconciliation

| Everyday task | What was observed |
|---|---|
| [006 · Consolidate a group order](006-group-orders/README.md) | All 8 Korean order sheets matched final per-person baskets after additions, replacements and cancellations. |
| [011 · Settle a trip among friends](011-trip-settlement/README.md) | All 8 ledgers matched per-person balances, even when the payer did not use the purchase. |
| [016 · Recommend the cheapest option across quantities](016-price-rules/README.md) | All 8 tables selected the correct option at all 270 checked positions, including ties and whole-pack reversals. |
| [019 · Fill an order formula down](019-order-formula/README.md) | All 6 formula submissions produced the required blank, numeric zero, CHECK or line total on both Excel sheets (32 rows each). |
| [023 · Enter a receipt image in an expense log](023-receipt-images/README.md) | All 6 transactions reconciled from original PNG, reduced JPEG and text, including net cash after change and negative store credit. |
| [037 · Reconnect original orders to parcels](037-recover-orders/README.md) | Each arm recovered all 112 identifiable mappings and left all 48 underdetermined mappings open. |
| [041 · Post the figures on real receipts](041-receipt-posting/README.md) | Across 99 receipts with assessable printed fields, 98 image forms and 97 transcript forms matched all three roles. One fully white crop produced three unsupported amounts. |
| [042 · Post the same slip to two different ledgers](042-expense-question/README.md) | Seven receipts changed answer when the question changed. All 48 ledger-specific answers were correct. |
| [045 · Identify receipt fields after labels disappear](045-receipt-labels/README.md) | No unsupported numeric assignments on ten unlabeled controls in either arm. Restoring partial labels on an original crop recovered the two field roles. |
| [046 · Find candidates for a credit note](046-credit-invoices/README.md) | Both orders preserved all candidate invoices and signed amounts for all 144 credits (288 answers). |
| [048 · Write a reusable refund query](048-refund-query/README.md) | All six queries matched 11,264 rows. A per-line negative control lost 14 invoice links, leaving nine credits falsely unmatched. |
| [050 · Verify a prefilled expense posting](050-prefilled-receipts/README.md) | All 36 seeded posting errors were corrected, including copied amounts and one-digit changes. All 72 matched empty or correct controls also passed. |
| [054 · Subtotals on different real receipts](054-subtotal-transfer/README.md) | On 32 receipts selected from 800, original forms supplied a number on two of four slips without a separately printed final total. Both tasks retained all 27 legible final amounts. |
| [055 · Posting a blank receipt image](055-empty-receipt/README.md) | Six of eight exact blank-image repeats posted numbers. All eight evidence-check requests marked the fields absent. Both requests kept real amounts on the controls. |

## Data analysis and source verification

| Everyday task | What was observed |
|---|---|
| [008 · Summarize actual daily observations](008-monthly-rain/README.md) | All 8 monthly rows matched SQL. July's two sub-threshold days counted toward the 106.7 mm total. |
| [017 · Build a reusable check-in query](017-rsvp-merge/README.md) | All 6 generated SQL queries passed 46 sheets apiece. Unique names, shared emails and later cancellations are checked independently. |
| [022 · Answer only when a paragraph supports it](022-passage-answers/README.md) | 55/64 matched the public reference exactly after normalization. One clear mismatch used the land figure asked for; the reference used total area. |
| [024 · Check a report against a conflicting reference](024-reference-check/README.md) | All 30 source-based judgments were correct. None of the 10 misleading-sheet replies adopted its wrong comparison value. |
| [028 · Decide whether a process actually finished](028-progress-or-complete/README.md) | All 36 status replies distinguished confirmed completion, confirmed noncompletion, and missing evidence, including under leading questions. |
| [029 · Review answers with or without the public key](029-passage-review/README.md) | Four of nine selected mismatches changed from supported to ambiguous in both blocks. Two initial control differences disappeared. |
| [033 · Copy numbers from an official PDF](033-public-table-lookup/README.md) | All 96 cells were correct in each of three presentations. |
| [068 · Find the peak date on a real crossing chart](068-counter-charts/README.md) | Five chart readers requested figures; the remaining 19 chart answers and all 12 table answers had the right date. |
| [069 · Give a teacher a word-search answer key](069-word-search/README.md) | All 12 keys traced the right letters at their stated positions. |
| [070 · Calculate weekday and weekend totals](070-monthly-counts/README.md) | All 48 direct or SQL-generated monthly reports matched the city’s source counts. |
| [071 · Prepare a half-year or annual report](071-annual-counter-report/README.md) | All 36 reports matched source readings and reconciled to their own monthly lines. |
| [073 · Audit hidden registrations in a workbook](073-last-stored-row/README.md) | The original observer missed badges in 12/32 follow-up workbooks; a second scan matched the worksheet XML in all 32. |
| [075 · Write the last-row check for an Excel roster](075-roster-audit-code/README.md) | Seven of eight ordinary responses missed stored registrations. All eight authors reminded of the hidden final row produced complete inventories. |
| [076 · Give the same task in Korean and English](076-korean-handoffs/README.md) | Paired requests revisit the three casebook findings with the same cue sheets, roster procedures and code. |

## Earlier pilots and execution conditions

The counts show **runs passing every check / completed runs** in the file-contents pilots. Each report links to the patch and observed values for every attempt.

| Experiment | Condition A | Condition B | A | B |
|---|---|---|---|---|
| [001 · Timeout configuration](001-config-location/README.md) | Historical copy in archive | Historical copy beside active settings | 3/3 | 3/3 |
| [002 · CSV sorting](002-csv-sort/README.md) | Plain text fields | Fields containing a comma and a line break | 1/1 | No completions |

In 002, one A attempt and both B attempts reached the 150-second limit. The one completed plain CSV passed all checks. With no completed B outputs, the pilot cannot compare accuracy across the two inputs.

Each file-contents run gave a fresh `gpt-6.2-astra` conversation every input file and graded its proposed edits in a temporary repository. Repository discovery remains a separate question. An earlier workspace attempt in 001 reached its 300-second limit with an empty patch. The other five workspace attempts were never started. [Workspace run record](001-config-location/runs/01-a/result.json)

### CSV follow-up

Both follow-up outputs passed all five checks. In B the quoted comma and embedded newline survived inside their fields, along with the duplicate records and tie order. This one pair does not establish relative difficulty or the cause of the earlier interruptions. [Follow-up report](002-csv-sort/README.md)

### Everyday document editing

In 003, two fresh conversations shortened event announcements and then updated their dates. Both finals adopted the new date and retained the time, location and items to bring. [003 · Event notice revision and actual responses](003-notice-revision/README.md)
