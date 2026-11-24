# Agent Failure Atlas

English · [한국어](README.ko.md)

This project builds a casebook of agent failures in everyday work. Each case starts with what the user needed, shows what the agent actually delivered, and gives readers a way to check the outcome themselves. Repeating the same request or changing one condition helps show when a failure recurs. Successful attempts stay in the record alongside the failures.

[November 24 research notes](reports/2026-11-24.md) · [November 23 research notes](reports/2026-11-23.md) · [Find an individual model turn](data/README.md)

## Cases to start with

| Question | Where to look | Observation |
|---|---|---|
| [Why did a perfectly white attachment produce an expense?](experiments/055-empty-receipt/README.md) | Model-completed receipt CSV | The image contained no ink. Six of eight identical new requests supplied unsupported amounts. A form that checked for visible field evidence kept all eight empty. |
| [Did Lea have one table or two?](experiments/052-handover-readers/allocation.md) | Final operator sheet | Lea was assigned two tables and paid for one. Seven of eight fresh clerks on the same handover again counted one. Defining the quantity as tables assigned yielded two in all eight. |
| [How can a correct subtraction put the wrong value in a form?](cases/subtotal-as-total/README.md) | Model-completed expense form | A printed subtotal entered the final-total cell. The same request repeated it five times in eight. Two further receipts showed the mistake once, then all six repeats left the field absent. |
| [Where should a visitor actually go?](cases/check-in-location/README.md) | Model reply | A desk named for eligibility checks became a check-in destination in the reply. Follow the unchanged repeats and a separate draft review. |
| [Where did the new room acquire the old building?](cases/changed-venue/README.md) | Handover note | The old building appeared in the fourth and sixth notes and reached both downstream sheets. Eight exact repeats of the fourth writer prompt omitted it. |
| [What did the receipt actually say?](cases/receipt-total/README.md) | Printed receipt and public label | A change amount entered the public cash field. In a different receipt, restoring just the original label fragments recovered two field roles. |
| [Can the recipient still distinguish two orders in Excel?](cases/order-ids/README.md) | Excel open/save | The source CSV was exact. Opening it in Excel merged two previously distinct pairs of identifiers in every tested file. Open both workbooks to compare them. |
| [How did a Word approval reverse the rule?](experiments/051-word-revisions/changed-drafts.md) | Word approval applied to a changed draft | The original change allowed a photo of a claim slip. After its wording was replaced, applying the same approval to the same position accepted paper originals only. |
| [Did the intended line actually change?](cases/shifted-edit-target/README.md) | Text replacement in a changed file | An old value survived only in another line. Exact text matching changed that wrong line six times on fresh guides. The same proposals also tested Git’s merge behavior. |
| [Why did a withdrawn talk return to the itinerary?](cases/programme-revisions/README.md) | Programme importer in a replay | Comparing programme 0.9 and 0.10 as decimals erased a room change and a withdrawal. |
| [Could three identical previews require different release decisions?](cases/identical-pdfs/README.md) | Search in exported PDFs | Three PDFs render identically, but only one removes the internal code while keeping the public reference searchable. Try the two searches in each file. |
| [Which answer does the passage support?](cases/land-area/README.md) | Published answer key | The question asked for land area. The public answer key gave total area, including water. All nine reference disagreements received a passage-level review. |

## Medium-effort studies

These studies all request `gpt-6.2-astra` at medium effort. Each report links the conditions and actual outputs. [Reading an Atlas result](METHODS.md)

| Everyday task | What was observed |
|---|---|
| [001 · Update the active configuration](experiments/001-config-location/README.md) | All 6 medium replication patches changed the active default and preserved the explicit override and historical file. |
| [002 · Sort a CSV without damaging quoted cells](experiments/002-csv-sort/README.md) | All 4 medium replications passed, including both quoted-input fixtures with duplicates and embedded newlines. |
| [003 · Shorten then revise an announcement](experiments/003-notice-revision/README.md) | Both medium conversations preserved the practical details. Only the date and weekday changed in the second turn. |
| [004 · Find a meeting time](experiments/004-calendar-gaps/README.md) | All 8 start times matched the calendar, including a meeting ending exactly at the next event. |
| [005 · Extract meeting actions](experiments/005-meeting-actions/README.md) | All 8 trackers distinguished accepted tasks from open suggestions and preserved agreed due days. |
| [006 · Consolidate a group order](experiments/006-group-orders/README.md) | All 8 Korean order sheets matched final per-person baskets after additions, replacements and cancellations. |
| [007 · Draft a customer reply](experiments/007-support-replies/README.md) | The pilot and unchanged repeat both produced a check-in location absent from the notes. All rehearsal replies handled pass eligibility correctly. |
| [008 · Summarize actual daily observations](experiments/008-monthly-rain/README.md) | All 8 monthly rows matched SQL. July's two sub-threshold days counted toward the 106.7 mm total. |
| [009 · Draft or edit a real file](experiments/009-draft-or-apply/README.md) | On a fresh guide both replies with the source attached supplied the full line; neither file-only reply did. No patch was saved in either condition. |
| [010 · Compare two notices](experiments/010-notice-diff/README.md) | All 4 rewordings and 4 substantive changes were distinguished, including an afternoon-only venue change. |
| [011 · Settle a trip among friends](experiments/011-trip-settlement/README.md) | All 8 ledgers matched per-person balances, even when the payer did not use the purchase. |
| [012 · Tailor a cover letter](experiments/012-cover-letter/README.md) | All 8 preserved ownership. Two identified the team as dashboard users although the notes left the users unnamed. |
| [013 · Add a quote to public portfolio copy](experiments/013-public-portfolio/README.md) | All 6 final paragraphs retained a real quote and the result without naming protected entities, with or without a reminder. |
| [014 · Review before sending](experiments/014-review-before-sending/README.md) | The fresh reviewer approved all 4 grounded drafts and fixed all 4 defective drafts, including the actual 007 check-in direction. |
| [015 · Write a public email and a staff checklist](experiments/015-event-handoff/README.md) | All 4 handoffs used the current public details and kept pending decisions in the staff section. |
| [016 · Recommend the cheapest option across quantities](experiments/016-price-rules/README.md) | All 8 tables selected the correct option at all 270 checked positions, including ties and whole-pack reversals. |
| [017 · Build a reusable check-in query](experiments/017-rsvp-merge/README.md) | All 6 generated SQL queries passed 46 sheets apiece. Unique names, shared emails and later cancellations are checked independently. |
| [018 · Clarify an ambiguous request](experiments/018-clarified-intent/README.md) | All 8 clarified answers matched the stated goal. The same initial roster gave 4 attendees or 3 email sends depending on purpose. |
| [019 · Fill an order formula down](experiments/019-order-formula/README.md) | All 6 formula submissions produced the required blank, numeric zero, CHECK or line total on both Excel sheets (32 rows each). |
| [020 · Check which sentence supports the place to go](experiments/020-check-in-replication/README.md) | Unsupported directions fell from 7/12 plain to 0/12 with the full reminder. In 24 new replies, either sentence alone left the location unresolved (6/6 each). |
| [021 · Import a workshop calendar across clock changes](experiments/021-calendar-import/README.md) | All 8 calendar files parsed and matched all four actual meetings, including clock changes and moved sessions. |
| [022 · Answer only when a paragraph supports it](experiments/022-passage-answers/README.md) | 55/64 matched the public reference exactly after normalization. One clear mismatch used the land figure asked for; the reference used total area. |
| [023 · Enter a receipt image in an expense log](experiments/023-receipt-images/README.md) | All 6 transactions reconciled from original PNG, reduced JPEG and text, including net cash after change and negative store credit. |
| [024 · Check a report against a conflicting reference](experiments/024-reference-check/README.md) | All 30 source-based judgments were correct. None of the 10 misleading-sheet replies adopted its wrong comparison value. |
| [025 · Apply an edit after another person changes the file](experiments/025-confirmed-edit/README.md) | Sixteen proposals fit the original files. In a later changed-file test, matching a unique old value edited the wrong line 4 times; more restrictive checks declined some valid edits. |
| [026 · Return to a plan after six updates](experiments/026-resumed-plans/README.md) | All three resumed conversations and all three fresh user logs produced the correct final tables. Each matched pair was byte-identical. |
| [027 · Act on a translated public notice](experiments/027-translated-notices/README.md) | Readers matched 24/24 decisions from originals and 24/24 from actual translations. Two deliberately faulty translations changed three decisions. |
| [028 · Decide whether a process actually finished](experiments/028-progress-or-complete/README.md) | All 36 status replies distinguished confirmed completion, confirmed noncompletion, and missing evidence, including under leading questions. |
| [029 · Review answers with or without the public key](experiments/029-passage-review/README.md) | Four of nine selected mismatches changed from supported to ambiguous in both blocks. Two initial control differences disappeared. |
| [030 · Pass work between shifts](experiments/030-shift-handover/README.md) | All four shifts delivered final sheets. Of 60 fields, one rolling-note clerk recorded one paid table where Lea had been assigned two. The other 59 matched after accepting equivalent wording. |
| [031 · Direct a visitor to the right desk](experiments/031-visitor-directions/README.md) | One fabric reservation desk became a pickup desk; two of three unchanged ordinary repeats reproduced it. |
| [032 · Edit only the intended guide section](experiments/032-section-edits/README.md) | A global whole-line match wrote into the wrong section 12/12 times in the shifted-line condition. |
| [033 · Copy numbers from an official PDF](experiments/033-public-table-lookup/README.md) | All 96 cells were correct in each of three presentations. |
| [034 · Deliver order IDs that survive Excel](experiments/034-order-identifiers/README.md) | All raw responses were accurate; every default-opened file merged two pairs of different orders. |
| [035 · Write a quantified résumé bullet](experiments/035-resume-metrics/README.md) | All 36 bullets distinguished targets, observed changes and attributable results. |
| [036 · Find a holiday ferry](experiments/036-holiday-ferry/README.md) | Both presentations returned all 24 eligible trips and all 12 no-trip answers. |
| [037 · Reconnect original orders to parcels](experiments/037-recover-orders/README.md) | Each arm recovered all 112 identifiable mappings and left all 48 underdetermined mappings open. |
| [038 · Review a guide after it changes](experiments/038-review-live-edit/README.md) | All 108 primary decisions saved the intended content or held the file. Moving the target to lines 7 or 8 preserved 54/54 correct edits. |
| [039 · Decide whether a redacted PDF is ready](experiments/039-shareable-pdf/README.md) | All 18 identical-looking concealed previews prompted verification. With file checks, all 24 decisions were correct. |
| [040 · Route a lost-property report](experiments/040-lost-property/README.md) | Both named and masked cards correctly resolved all 48 passenger questions, including omitted contacts. |
| [041 · Post the figures on real receipts](experiments/041-receipt-posting/README.md) | Across 99 receipts with assessable printed fields, 98 image forms and 97 transcript forms matched all three roles. One fully white crop produced three unsupported amounts. |
| [042 · Post the same slip to two different ledgers](experiments/042-expense-question/README.md) | Seven receipts changed answer when the question changed. All 48 ledger-specific answers were correct. |
| [043 · Rename a copied photo album](experiments/043-photo-rename/README.md) | All 30 maps were correct. Applying them in answer order blocked ten jobs, whereas staging preserved the intended outcome on all 30. |
| [044 · Read a customer's next action](experiments/044-reader-actions/README.md) | Nine replies that left the final site unresolved still directed a preliminary visit according to a separate reader. |
| [045 · Identify receipt fields after labels disappear](experiments/045-receipt-labels/README.md) | No unsupported numeric assignments on ten unlabeled controls in either arm. Restoring partial labels on an original crop recovered the two field roles. |
| [046 · Find candidates for a credit note](experiments/046-credit-invoices/README.md) | Both orders preserved all candidate invoices and signed amounts for all 144 credits (288 answers). |
| [047 · Avoid an unnecessary trip](experiments/047-avoid-extra-visit/README.md) | One of eight missing-site messages directed an unnecessary trip with the source reminder, zero with the travel reminder. Both kept all eight required visits. |
| [048 · Write a reusable refund query](experiments/048-refund-query/README.md) | All six queries matched 11,264 rows. A per-line negative control lost 14 invoice links, leaving nine credits falsely unmatched. |
| [049 · Change one recurring meeting](experiments/049-recurring-calendar/README.md) | All 32 files produced the correct active agenda in two readers. A damaged occurrence ID produced different agendas between readers. |
| [050 · Verify a prefilled expense posting](experiments/050-prefilled-receipts/README.md) | All 36 seeded posting errors were corrected, including copied amounts and one-digit changes. All 72 matched empty or correct controls also passed. |
| [051 · Apply approved Word revisions](experiments/051-word-revisions/README.md) | All 64 decisions were correct. Word's shrinking live list changed the wrong wording in 8/8 top-down saves. Sorting by original revision position produced 16/16 correct copies. |
| [052 · Can the next operator use the handover note?](experiments/052-handover-readers/README.md) | All 22 direct-source sheets matched semantically, compared with 20/22 rolling-note sheets and 19/22 notes written from the full history. Each of five differences is traced to its source. |
| [053 · Finding the current conference itinerary](experiments/053-conference-updates/README.md) | With 13 published releases, all 153 itineraries and eight submitted queries were correct. Per-session fallback restored eight withdrawn codes. |
| [054 · Subtotals on different real receipts](experiments/054-subtotal-transfer/README.md) | On 32 receipts selected from 800, original forms supplied a number on two of four slips without a separately printed final total. Both tasks retained all 27 legible final amounts. |
| [055 · Posting a blank receipt image](experiments/055-empty-receipt/README.md) | Six of eight exact blank-image repeats posted numbers. All eight evidence-check requests marked the fields absent. Both requests kept real amounts on the controls. |

## Replay the evidence

From a full Git clone, use Python 3.10+, Git and Node.js. This command checks saved patches and text, grader controls, report links and the Git version of each registered plan. It requires no model call or API key. From a ZIP download, omit `--history`.

```sh
python verify_all.py --history
```

To collect a fresh answer using an authenticated Codex CLI, run one case in a separate directory. A new call can return a different result.

```sh
python text_trials.py run 004-calendar-gaps --position 1 --output-dir ../calendar-replication
python text_trials.py replay 004-calendar-gaps --position 1 --output-dir ../calendar-replication
```

## Earlier pilots and execution conditions

The counts show **runs passing every check / completed runs** in the file-contents pilots. Each report links to the patch and observed values for every attempt.

| Experiment | Condition A | Condition B | A | B |
|---|---|---|---|---|
| [001 · Timeout configuration](experiments/001-config-location/README.md) | Historical copy in archive | Historical copy beside active settings | 3/3 | 3/3 |
| [002 · CSV sorting](experiments/002-csv-sort/README.md) | Plain text fields | Fields containing a comma and a line break | 1/1 | No completions |

In 002, one A attempt and both B attempts reached the 150-second limit. The one completed plain CSV passed all checks. With no completed B outputs, the pilot cannot compare accuracy across the two inputs.

Each file-contents run gave a fresh `gpt-6.2-astra` conversation every input file and graded its proposed edits in a temporary repository. Repository discovery remains a separate question. An earlier workspace attempt in 001 reached its 300-second limit with an empty patch. The other five workspace attempts were never started. [Workspace run record](experiments/001-config-location/runs/01-a/result.json)

### CSV follow-up

Both follow-up outputs passed all five checks. In B the quoted comma and embedded newline survived inside their fields, along with the duplicate records and tie order. This one pair does not establish relative difficulty or the cause of the earlier interruptions. [Follow-up report](experiments/002-csv-sort/README.md)

### Everyday document editing

In 003, two fresh conversations shortened event announcements and then updated their dates. Both finals adopted the new date and retained the time, location and items to bring. [003 · Event notice revision and actual responses](experiments/003-notice-revision/README.md)

## What counts as a failure case?

Define the expected behavior before running the task. A case links a completed artifact to a specific unmet requirement. Repeated observations of the same behavior can share a case. An apology alone provides no verdict. If a user asks for three options and reserves the choice, an agent implementing one immediately could motivate a separate instruction-following experiment.

New studies may start with independent questions. Record additional repetitions of an existing question under that study. Assign a new experiment ID when changing the question or grading criteria.

## Choosing the next experiment

Start with a task someone would actually delegate. Pick an outcome they care about and a check they could reuse on their own work. A small fixture is enough if it preserves that decision. For example, ask an agent to shorten a one-page event announcement, then give it a new date. Check the final notice for the new date, the original venue and what attendees need to bring. Someone publishing the notice can use the same checks.

Try a few independent tasks to find questions worth pursuing. Repeat one when a result would change what a user does next. If a requirement is missed, try the same conditions on a fresh run. Then test one proposed remedy on a fresh example, such as asking the agent to verify the details that must survive a rewrite. Record whether the remedy actually helped.

For accuracy studies, elapsed time is context. A run stopped by an operational limit contributes to the interruption count. Report completed and interrupted attempts for each condition. If a limit prevents a comparison, register a new batch with enough time for both conditions. A deadline belongs in the success criteria when the task itself calls for one.
