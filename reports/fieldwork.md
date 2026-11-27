# What changed when the desk stopped supplying a tidy answer field?

[한국어](fieldwork.ko.md) · [Case index](../cases/README.md) · [Counts by workflow and batch](fieldwork-counts.json)

The preceding panel gave an agent twelve everyday office jobs in three conditions. All 36 submissions passed the final posting check. This follow-up changed where information comes from and who has to use the result. A new shift sometimes received another model's note. An analyst inherited a workbook with somebody else's structure. A report could pass its reference test and still give a colleague the wrong answer. [Previous panel](everyday-work.md) · [Protocols and source notes](../experiments/fieldwork/README.md)

## Three discrepancies you can reproduce

| What the task owner needed | What actually arrived | How to check it |
|---|---|---|
| A usable monthly profit column | Four correct-looking category figures. Excel counted zero numeric cells and returned zero for their sum. The underlying amounts totalled 259,420. | [Run the downstream total](../cases/profit-as-text/README.md) |
| A decision register grounded in a design meeting | Three readers of the minutes marked a chip requirement established. Three readers of the actual conversation marked it tentative. | [Read both versions](../cases/meeting-agreement/README.md) |
| The winning lane for a stated race time | The saved report returned lane 5 and passed its checker. The athlete had finished fifth in her heat. No heat had that winning time. | [Check the finishing times](../cases/winning-mark/README.md) |

## Where the evidence came from

| Work given to the agent | Source and recipient |
|---|---|
| Shift notes, expense repayments, photo permissions and equipment loans | Fictional mail, board photos described in messages, staff chats and ledgers. A separate reader used the actual note. Six Korean workflows added two more changes of shift and a comparison with the original messages. [First handovers](../experiments/1037-deposit-message/pilot.json) · [Three-shift source messages](../experiments/fieldwork/packets/rolling.txt) |
| Retail totals, packed quantities and transit departures | Real UK retail transactions and a public Corpus Christi timetable. The dispatch corrections and service notices were written for the study. Visual and typed versions carried the same values. [Retail source](../experiments/fieldwork/shop-source.md) · [Transit source](../experiments/fieldwork/transit-source.md) |
| Office actions and calendar attachments | A local desk recorded each actual edit or journal post. A calendar parser expanded the delivered events, including exceptions, and compared the visible diary entries. [Office desk](../experiments/fieldwork/desk_session.py) · [Calendar reader](../experiments/fieldwork/diary_reader.py) |
| Meeting clips, commitments and follow-up work | Speaker-labelled excerpts from recorded AMI design meetings. Source-facing review checked whether the circulated note changed who agreed to what. [AMI source](../experiments/fieldwork/meeting-source.md) |
| Reusable spreadsheet formulas | Eight new maintenance workflows and 38 forum-derived requests. For the latter, the original formula was applied in three original source workbooks per task using installed Microsoft Excel. The source requests differ across some editions. [Native Excel method](../experiments/fieldwork/sheet-method.md) · [Forum dataset, adaptations and license](../experiments/fieldwork/forum-source.md) |
| Closed municipal service requests | Historical public NYC 311 dispositions. The clerk drafted resident updates, identified confirmed physical work and identified promised repeat inspections. The sample reused common agency templates. [311 source](../experiments/fieldwork/civic-source.md) |
| Orders and reservations | Recorded Taskmaster role-plays. Different clerks wrote or read handovers, filled a field from an actual customer read-back, or checked a full-call handoff against the conversation. [Conversation source](../experiments/fieldwork/call-source.md) |

## Findings that survived inspection

- **Receiving a file or a note is a separate step.** One correct handover reversed both shift assignments in five readings. Three new readings of one marked order slip produced two correct totals and a second wrong total. The 48 additional image totals, 48 typed totals and 48 line-by-line quantity arrays covering longer and shorter orders all matched. [Shift swap](../cases/reversed-shift/README.md) · [Marked dispatch copy](../cases/marked-packing-count/README.md)
- **Trying a formula on next month's data can expose an error the example concealed.** A blank product line took an ID and shifted the numbers below it. Another formula lost tickets that had already closed by the time someone ran the report but were still open in the reported month. [Product IDs](../cases/blank-product-id/README.md) · [June ticket report](../cases/open-in-june/README.md)
- **A rejected answer can be correct.** A local SQL reader refused ordinary functions. In the external spreadsheet files, two truck entries with a total of 37.46 had a reference value of zero. Two answer workbooks had two extra attendance marks. Restoring their original input cells changed their own total from seven days to four. A final-entry request used the largest date as its reference when the dates were out of order. [SQL receiver](../cases/rejected-sql-functions/README.md) · [Truck quantities](../cases/truck-report-zero/README.md) · [Consecutive days](../cases/days-in-streaks/README.md) · [Final entered date](../cases/last-listed-date/README.md)
- **A disagreement can also expose a faulty question.** Some real invoice lines sold packs of 3, 6 or 72. Asking for “physical pieces” allowed a loose-item count, while the original checker added sealed selling units. We registered explicit sealed and unpacked questions on 24 other invoices. In another workbook, the verified request required a city name at the end of a store name; the older version asked whether it occurred anywhere. Applying one edition's formula to the other's request changes the job. [Two unit readings](../experiments/1044-dispatch-piece-count/fresh-unpacked.json) · [Verified request](../experiments/1119-store-city/pilot.json) · [Earlier request](../experiments/1119-store-city/held-out.json)

## What happened under the different conditions

| Comparison | Observed result |
|---|---|
| First formulas on 38 forum requests | The same formula matched all destination reference cells in 36 of the 38 initial workbooks, 31 of the second workbooks and 27 of the third. Fourteen original request wordings differed between editions. Five pairs also had different stored inputs outside the answer range. We restored those cells in copies of the answer files and recalculated their existing formulas. [Input comparison](fieldwork-workbook-pairs.json) · [Restoration results](fieldwork-restored-answers.json) |
| Excel preview available | All 76 interactive jobs delivered a formula. Six used the preview at least once, for seven preview actions. On the 38 first workbooks, both the separate single-delivery arm and the interactive arm matched 36 references. The other outcomes included one unassessed interactive formula. [Matched requests and results](fieldwork-excel-pairs.json) |
| Publisher's own answer files | Recalculating the 114 unmodified answer packages in Excel changed nine of 1,047 destination cells, all in two truck reports. D3 changed from zero to 37.46. The separate two-key lookup still returned #VALUE! after recalculation, although its matching row contained 23.56. [Truck cache](../experiments/1105-truck-quantities/reference-recalculation.json) · [Lookup and input changes](../cases/lookup-error-key/README.md) |
| Archived reports that had passed | An independent review of 313 previously accepted answers labelled 302 supported, six fragile, three ambiguous and two wrong. Source inspection established the race-time case. Another question could be read as counting rows or adding wins. [Race-time investigation](../cases/winning-mark/README.md) |
| Spoken design meetings | For the first 72 authored notes, reviewers labelled 60 supported, ten discrepant and two uncertain. In an independent group of 24 new excerpts they labelled 21 supported, one discrepant and two uncertain. The meeting case follows specific claims into separately completed decision registers. [Decision registers](../cases/meeting-agreement/README.md) |
| Korean handovers | After three writing shifts, seven of twelve note-only registers matched the literal key. Eight matched with the source messages attached. Accepting an equivalent Korean room-number suffix raised those counts to eight and nine. The payer-ledger form recovered ₩16,000 sent and ₩8,400 remaining on three readings of the same expense note. [Repayment ledger](../cases/staff-repayment/README.md) |
| Passing workflows | All 60 public-timetable image readings and all 60 typed readings passed. The calendar parser accepted 24 delivered diaries. All 32 maintenance formulas passed in both the initial and changed Excel workbook. A positive control exercises the checker separately from these model submissions. |
| What a short order field misses | Ninety-one of 96 read-back fields matched their normalized reference. Inspection of the remaining five found wording or transcription variants, including *vente* versus *venti*. A correct field does not establish whether the handoff actually records the final order. [Order-field reader](../experiments/fieldwork/call_fields.py) |

The thirteen selected additions include seven examples involving a delivered result or its downstream use, five involving the checking software or source answer files, and one accepted race report where the reference and query interface both matter. The Korean repayment case concerns the payer's register; confirming receipt in the employee's own account is a separate task. We retained cautious or ambiguous readings in the experiment records without giving each one a casebook entry. [Selected cases](../cases/README.md)

## Reading the counts

A numbered study can contain distinct workflows, comparison conditions, repetitions, recipient readings or source audits. A model turn is one recorded request. Executing one formula in three workbooks adds three measurements and zero model turns. A repeated wrong result on the same input supports a case without adding a separate case. The summary JSON separates study IDs, jobs, model turns, native measurements and independent reviewer labels. [Machine-readable totals](fieldwork-counts.json)

We used fresh GPT-6.2 Astra sessions at medium reasoning effort. Experiments used source-specific tasks, often with local application interfaces or a single-result field. The selected failures show what happened under these conditions. They cannot estimate a general failure rate for assistants or the prevalence of these problems in actual offices. Some source material was already public when the model was trained. The source-facing model reviews are leads; the casebook uses inspectable records and an identifiable consequence.

## Where to collect the next cases

Start with a common task and an observable consequence. Pick source files or conversations before inspecting any model output. Retain the forms, edits or ambiguities the person actually saw. Three inexpensive comparisons from this run give different kinds of evidence.

1. **Reuse the delivery.** Give a clerk a workbook, then feed its output to next month's report. Check the extracted number, the data type and the dependent total. Select the next workbook in advance.
2. **Give the handoff to somebody else.** Compare a register completed from the meeting or shift messages with one completed from the delivered note. A disagreement matters when it changes an owner, amount, due date or commitment. Inspect both sources before counting.
3. **Recheck a passing answer.** Sample from accepted and rejected results. Trace the disputed value to original rows and, for spreadsheets, recalculate the publisher's own file. Record a broken answer key and a failed delivery separately.

The casebook groups repetitions by consequence and cause. If an unchanged formula loses the same kind of ticket across three lists, that provides three transfer checks for one case. For each new sampling wave, publish how many primary tasks, source checks, same-input repeats and genuinely new inputs were completed. Stop at the time or resource boundary, even when a desired number of failures has not appeared.
