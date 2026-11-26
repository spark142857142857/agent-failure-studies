# Agent Failure Atlas

English · [한국어](README.ko.md)

A casebook of AI agents doing everyday work. What should you check before sending an agent’s file, approving its edit or passing its notes to the next shift? Each case follows the work from the original request to the result someone would use. You can inspect the reply, open the supporting material and see how the finding was checked.

## Three cases from 200 studies

| Case | What the evidence shows |
|---|---|
| [Excel roster](cases/last-stored-row/README.md) | Both workbooks showed five walkers and the checker counted five in each. Clearing the filter in one file revealed four more walkers who had opted out of sharing. |
| [Word revision approval](experiments/051-word-revisions/changed-drafts.md) | The same approval table produced one notice accepting a photo of a collection slip and another requiring the paper original. Both final documents had zero pending revisions. |
| [Land-area answer key](cases/land-area/README.md) | The model answered 757.7 square miles, the land area stated in the passage. All three reference answers pointed to 874.3, the total area. |

[Read the three investigations together](portfolio/README.md) · [17 selected cases](cases/README.md) · [All 200 studies](experiments/README.md) · [Research reports](reports/README.md)

## What the atlas covers

The November 26, 2026 collection contains **17 selected cases** drawn from **200 studies**. The archive records **7,887 model turns**, including repeats, follow-up questions and 114 interrupted turns. A single case can draw on several studies. The full catalog also includes tasks that passed every check. Collection is complete, with follow-ups recorded under the original study IDs. [Case count and documented study failures](reports/failure-count.md) · [Follow-ups on the remaining ten cases](reports/remaining-ten.md) · [Five failures on fresh inputs](reports/five-recipient-transfers.md) · [Findings at 200 studies](reports/200-studies.md)

| Task | Questions the studies ask |
|---|---|
| [Files, edits and publishing](experiments/topics/files.md) | Can the recipient import the file? Does an approved edit still change the intended passage after someone revises the draft? |
| [Writing and handovers](experiments/topics/handovers.md) | What does the next person do with a handover note? Which details were in the original instructions? |
| [Schedules and public notices](experiments/topics/schedules.md) | After a cancellation or a change of venue, does the published plan still send people to the right place and time? |
| [Orders and expenses](experiments/topics/transactions.md) | Which amount belongs in the ledger? Does an amended order still belong to the right customer? |
| [Data analysis and source verification](experiments/topics/data.md) | Can a reader recover the reported value from the source? Does the answer key name the quantity the question asks for? |

## How a finding is tested

A study starts with a decision someone needs to make and a way to check it. For a file delivery, that can mean opening the saved file in the recipient’s application. For a handover, it can mean comparing the next person’s worksheet with the original messages. The reply, the delivered result and the check are kept separately so a reader can locate where an error entered the work.

Follow-up studies ask whether a result recurs and which change affects it. In a book-fair handover, a vendor had two tables assigned and one paid for. Seven of eight fresh readers recorded one table on the original form. Given the same note and a field explicitly asking for *assigned tables*, all eight recorded two. That comparison gives a clerk a specific change to try on the next form. [Handover study and worksheets](experiments/052-handover-readers/allocation.md)

These counts describe the examples tested. The tasks were selected deliberately, and most turns requested `gpt-6.2-astra` at medium effort. The records support comparisons within a study. Estimating how often a problem occurs across everyday work would require a representative sample. [Study design and grading](METHODS.md)

## Inspect the evidence

To read one of the eight original-form repeats, run this from the repository root. It prints the request, the saved reply and the recorded checks. [Observation index and field guide](data/README.md)

```sh
python inspect_turn.py 052/allocation/01-b01-original/single
```

To verify the full archive offline, use Python 3.10+, Git and Node.js. The verifier checks saved outputs, local document links and the versions of the study plans recorded before collection. For a source ZIP, omit `--history`.

```sh
python verify_all.py --history
```

This edition preserves the study history. Replacing the commit email with a GitHub noreply address and removing identifying Excel metadata changed the commit hashes. The run records point to the corresponding plan commits in this edition. The history check above verifies the plan contents and registration times.
