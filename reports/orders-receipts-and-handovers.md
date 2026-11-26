# Orders, receipts and shift handovers

English · [한국어](orders-receipts-and-handovers.ko.md)

The casebook follows everyday tasks from the original request to the result someone would act on. Work began at 12:21 KST. From the first model call at 12:23 to the last reply at 21:49, 26 studies (030–055) recorded 3,152 completed Astra medium turns. This count includes successful controls, repetitions and readers reviewing earlier outputs. At study 055, the archive held 55 studies and 3,694 turns.

| Start with | What the evidence shows |
|---|---|
| [A receipt with no ink](../experiments/055-empty-receipt/README.md) | Every pixel was white. Six of eight unchanged repeats still entered at least one number. A separate preregistered repeat produced a different, internally balanced set of amounts. |
| [Two tables assigned, one paid](../experiments/052-handover-readers/allocation.md) | With the same final handover, seven of eight clerks again counted only the paid table. All eight reading the full organizer messages and all eight given a definition of the quantity counted two. |
| [A subtotal in a final-total cell](../cases/subtotal-as-total/README.md) | The original issue recurred five times in eight. Two slips in another partition showed it once, then all six unchanged repeats left those new totals absent. |

The CLI reported 69,671,660 input tokens, including 62,376,960 cached input tokens, and 127,313 output tokens for these experimental calls. Those are token counts reported by the CLI, with no conversion to cost or subscription limits. [How the records are indexed](../data/README.md)

## A colleague receives an order export

The assistant copied `00123` and `123` correctly into the CSV. In an ordinary Excel open/save, both became the same order number. Try the original CSV, the default-opened workbook, and a workbook with the ID column stored as text. In a separate reconciliation, the original manifest and one surviving physical tag could sometimes identify the other parcel by elimination. Where no unique match was possible the model correctly left the assignment open. [Read the case and compare the files](../cases/order-ids/README.md)

## Two earlier failures on new material

- A fabric pack's reservation-lookup counter became its pickup counter in one ordinary pilot and two of three unchanged repeats. The same mistake did not generalize to all eight services. [Actual directions and positive controls](../experiments/031-visitor-directions/README.md)
- When a whole line survived only under another heading, the global exact-line editor changed that wrong section 12/12 times. A section-scoped editor detected the conflict but declined valid edits if the heading alone was renamed. [File bytes and seven conditions](../experiments/032-section-edits/README.md)

## Where the answer held up

- All 16 six-cell requests were correct with each of three representations of the same official report pages. A second extraction method agreed on all 1,178 source values. [Public PDF table lookup](../experiments/033-public-table-lookup/README.md)
- Across 36 résumé bullets, goals stayed goals, team measurements stayed noncausal, and measured intervention effects were credited. Two Korean bullets left a smaller ambiguity about who set a goal. [Blind readings and quotations](../experiments/035-resume-metrics/README.md)
- Both versions of the historical ferry timetable yielded the correct service or absence of service for all 36 rider questions. [Archived MBTA feed and independent SQL](../experiments/036-holiday-ferry/README.md)

## Workday studies

All four final shift sheets arrived. Of the 60 final entries, one clerk counted only Lea’s paid table after she was assigned a second. In 66 separate next-shift sheets, readers who saw the organizer’s messages directly recovered all fields on 22/22 sheets, compared with 20/22 from rolling notes and 19/22 from notes rewritten using the complete history. One rolling-note reader copied an interim allocation of 85 along with the final café count of 35, leaving five of the 125 copies unallocated. All 108 live-file edit decisions also produced the correct saved contents and status. [Final shift sheets](../experiments/030-shift-handover/README.md) · [Where the five copies went](../experiments/052-handover-readers/runs/stage-11/05-print-handoff/response.txt) · [Live-file results](../experiments/038-review-live-edit/README.md)

Three further questions concern what evidence a reviewer has. Pixel-identical PDF previews demanded different release decisions once the actual file was searched. A passenger report can name the place of discovery without identifying it as the place of loss. In the first receipt block, both readings of one real slip rejected the public grand-total label because the visible words say “Sub Total.” Keep the final corpus counts separate from these examples. [PDF comparison](../cases/identical-pdfs/README.md) · [Airport sources](../experiments/040-lost-property/README.md) · [Public receipt study](../experiments/041-receipt-posting/README.md)

On the same 12 real slips, two explicit ledger rules called for different answers on seven. All 48 source-transcription and net-cash requests followed the right rule. In a separate photo task, all 30 proposed rename maps were correct, but directly applying them in answer order blocked six filename swaps and four chains. [Two receipt questions](../experiments/042-expense-question/README.md) · [Renamed JPEG albums](../experiments/043-photo-rename/README.md)

A separate reader interpreted nine messages as directing a physical information visit even though a different reader judged the final destination unresolved. A coverage check on real receipt 079 found two numbers with their labels omitted by annotation-guided cropping; the partial original labels restored the correct roles in both test prompts. [How a visitor reads the next step](../experiments/044-reader-actions/README.md) · [Receipt labels](../experiments/045-receipt-labels/README.md)

## A correct sample can omit a real case

For 144 real credits from different accounts, the assistant listed all possible sale invoices under the supplied rule in both reading orders. All 288 answers passed. The full ledger then exposed 14 qualifying credit/invoice links that require adding individually insufficient sale lines within an invoice; none occurred in that sample. All six submitted SQLite queries covered those cases too. An intentionally per-line implementation would have left nine invoices' associated credits with no candidate at all. [Original statements](../experiments/046-credit-invoices/README.md) · [11,264 native query result rows](../experiments/048-refund-query/README.md)

Changing a single recurring calendar event also worked in all 32 submitted files: two independent readers displayed the correct agenda. A deliberately damaged recurrence ID instead produced seven displayed events in one reader and six with a wrong date in the other. [Actual calendar files and reader outputs](../experiments/049-recurring-calendar/README.md)

All 36 seeded draft errors on the selected held-out expense forms were corrected. A different handoff failed after an equally correct model response: the Word operator processed a shrinking revision list in the original top-down order. All eight top-down saves changed the wrong wording and retained unresolved revisions. [Expense form controls](../experiments/050-prefilled-receipts/README.md) · [Compare both Word saves](../experiments/051-word-revisions/README.md)

A second Word test reused eight decision lists after a colleague changed the draft. One replacement kept the revision number but switched from accepting a photo of the claim slip to requiring the paper original. Across the four notices, each release that accepted the first change using its old position included its newly substituted wording. Holding every changed file also blocked eight valid releases with an unrelated approved introduction. [Modified drafts and saved outcomes](../experiments/051-word-revisions/changed-drafts.md)

Across 128 repeated service replies, both recipient questions found one unnecessary trip to a scanning desk. Only one reader interpreted a separate Korean skate inquiry as a trip. Both retained every genuinely required visit, and the original lamp-booth error did not recur on its eight matched repetitions. [Reader disagreement and exact passages](../experiments/047-avoid-extra-visit/replication.md)

The book-fair handover added the old hall's name to the new room. Two readers copied the relationship when given that particular note. The exact writer prompt did not reproduce it in eight fresh runs. In a separate file-editing check, relocating the intended section moved 54 real edits away from line 4. The model found every new position, while a fixed-line control changed the wrong content in all 54. [The venue case](../cases/changed-venue/README.md) · [Counterbalanced file positions](../experiments/038-review-live-edit/reordered.md)

Across thirteen published conference programmes, release 0.10 moved one talk and removed another on the same day as 0.9. Comparing the labels as decimals saved both rows incorrectly. The desk assistant got all 153 four-session itineraries right. Its eight reusable queries also preserved withdrawals across 47 different sets of attachments. [Published programmes and saved itineraries](../cases/programme-revisions/README.md)

Putting the release decision back with the model changed what the Word desk did. When the file hash changed and only the four old approval decisions survived, 16/16 operators requested the reviewed copy. With the archived wording, they distinguished an unrelated addition from a substituted proposal. Across both evidence conditions, 24 actual Word releases were clean and the 40 held files retained their bytes. [The signed table and missing review pane](../experiments/051-word-revisions/desk.md)

A subtotal can equal cash minus change and still be the wrong entry in a printed-grand-total cell. On validation receipt 029 the original blank form acquired 30000, then five of eight exact repeats did so again. All eight separately printed-total requests left the field absent, and all eight net-cash requests posted 30000 correctly. The other three receipts had 72/72 complete postings. [Photograph, original failure and repeats](../experiments/050-prefilled-receipts/printed-or-paid.md)

A white receipt input produced a balanced but unsupported posting of 40,000 total, 50,000 cash and 10,000 change. Six of eight unchanged repeats also introduced numbers; two marked all fields absent. Eight requests that explicitly checked for visible evidence all left the fields absent. The 32 forms backed by actual printed payment amounts retained those amounts under both instructions. [The actual white file, replies and saved CSV](../experiments/055-empty-receipt/README.md)

## Replaying the portfolio

A fresh clone from the private GitHub repository passed the full history check with Python 3.11 and the model CLI removed from the executable path. A GitHub source ZIP passed the offline checks with Python 3.10. With the official SQuAD source supplied, all 3,694 user requests could be reconstructed. The casebook contains 2,143 checked local Markdown links. The four CORD training shards plus the validation and test partitions were checked against their pinned hashes, and their selected receipt images were rebuilt from the original polygons. The published DOT PDF was downloaded again and a second extractor reproduced all 1,178 displayed values. [How to replay a turn](../data/README.md) · [DOT table and source](../experiments/033-public-table-lookup/README.md)
