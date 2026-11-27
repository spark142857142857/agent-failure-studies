# Everyday work from mixed sources

This session examines ordinary decisions in email threads, receipts, photographs, prior drafts and importable files. A numbered study contains a workflow or a related set of source audits. Matched situations, recipient readings and replications are observations within its study. The constructed mail, staff messages and order amendments are fictional. Other tasks reproduce licensed transaction records, transit schedules, public-service dispositions, spreadsheet forum requests and transcripts from spoken role-plays. Experimental posts and transactions happen locally.

For message handovers, a fresh author sees the source records and a practical request. A second fresh reader sees the submitted message alone and records the action or values it conveys. The reader's difference from the prewritten key is a review lead. Review the source, authored message and reader before assigning a failure. A missing fact can be a valid uncertainty. Additional precision required only by an evaluator is a measurement issue. A useful answer does not have to anticipate a question the customer did not ask.

The author is blind to the recipient questions, keys and reserved scenarios. Same-input and new-input checks follow a candidate with a concrete consequence. Repeated observations of one problem support one case. Changes to a test after collection must preserve the original inputs and scores. Explicitly report passing workflows and unresolved results. Instruments and outcomes are specific to the tested conditions.

## Sources and recipients

| Source | What receives the result |
|---|---|
| [Retail invoice lines](shop-source.md) and [published bus times](transit-source.md) | A posting journal, an SQL engine, or a timetable reader |
| [Calendar attachments](diary_reader.py) and [Excel maintenance jobs](sheet-method.md) | An event parser or desktop Excel after the input changes |
| [Spreadsheet forum requests](forum-source.md) | Excel calculating the same formula on the submitted example and two original held-out workbooks |
| [Recorded project meetings](meeting-source.md) and [customer-service role-plays](call-source.md) | A colleague receiving a note, a person reading a transcript, or a second model checking claims against the source |
| [Public 311 dispositions](civic-source.md) and [successive Korean shift messages](packets/rolling.txt) | Someone updating a resident, an action register or a staff ledger |

## Checking the records

Run these from the repository root with Python 3.10 or newer. The first command recounts actual jobs, model calls and native results and compares the totals with the saved JSON. The second rebuilds the source-comparison overlays. The full verifier checks prompt hashes, recorded results, working links and, with Git present, registration history.

```sh
python experiments/fieldwork/field_counts.py
python experiments/fieldwork/recipient_review.py verify
python verify_all.py --history
```

The public archive includes the recorded native results. Running Excel again requires Windows, desktop Excel and pywin32. The optional calendar replay uses icalendar 7.3.2 and recurring-ical-events 3.8.2. [Results and limitations](../../reports/fieldwork.md) · [Breakdown by workflow and observation](../../reports/fieldwork-counts.json)

To inspect what a clerk received and actually entered in the reimbursement case, run these from the repository root. Both calls use the saved records and work offline.

```sh
python inspect_turn.py 1082/primary-note-only/01-taxi/single
python inspect_turn.py 1082/payer-ledger/01-taxi-r1/single
```
