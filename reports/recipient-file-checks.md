# What recipients find when they open a file

English · [한국어](recipient-file-checks.ko.md) · [Project overview](../README.md)

The **21 studies (056–076)** recorded **1,084 completed model turns** and 0 interruptions. We added three distinct entries to the casebook and retained successful controls, exact repeats and transfers alongside them. Every new turn requested `gpt-6.2-astra` at medium effort.

## Three cases to open

| Everyday request | What went wrong | What to check |
|---|---|---|
| [Make a subtitle file or importable contact](../cases/verbatim-file-import/README.md) | Saving the whole reply produced 56 unreadable files in the original pilots. The data inside each single code block was correct. | Open the exact bytes destined for the recipient in the subtitle player or contact parser. |
| [Check an event roster before sharing](../cases/filtered-roster/README.md) | A reviewer rejected a clean Excel workbook and named three registrations absent from it. One of four fresh reviewers repeated the mistake, and a reviewer named four absent registrations on a different event. | Reopen the exported file and compare its stored badge IDs with the opt-in list. |
| [Write the checker for that roster](../cases/last-stored-row/README.md) | Our own first checker skipped a hidden trailing row in four real exports. Seven of eight fresh responses to an ordinary coding request also omitted at least one stored badge on the follow-up workbooks. | Compare the checker's output with sheet XML, then test a copy in which the last registrations are hidden. |

The roster studies measure two different errors. A model review demanded unnecessary rework. Separately, the research code used to establish the answer key returned incomplete inventories. After reopening all 64 initial and transfer exports, four listings needed correction and none of the release decisions changed. We kept the original prompts, the original answers and the correction. All roster entries are fictional. [Corrected recipient inventories](../experiments/067-filtered-rosters/recipient-audit.json)

## What else held up

- Seating requests covered groups of three, odd/even numbering, aisle boundaries, the single-seat booking rule and section totals. All 156 choices and counts met the stated rules. [Getting seats together](../experiments/056-seat-map/README.md) · [Theatre numbering](../experiments/059-theatre-sections/README.md) · [Booking rule](../experiments/062-single-seat-gap/README.md) · [Remaining seats](../experiments/065-tickets-left/README.md)
- Reordered training videos and repeated scenes produced 24 correct subtitle files. On a fresh cut, 12 model-selected commands delivered exact files. Changing only the times in a previous command yielded 6/24 correct files. All 36 model requests for a cut through a cue routed to an editor. [First timeline edits](../experiments/058-caption-cuts/README.md) · [Reordered clips](../experiments/063-edited-training-clips/README.md) · [Choosing a tool](../experiments/066-trim-sidecars/README.md) · [Reusing a command](../experiments/072-reused-clip-command/README.md)
- All 32 lunch pickup lists and 12 word-search answer keys were correct. On Seattle crossing charts the reader asked for figures five times, each on a one- or two-pixel near tie. No answer supplied an incorrect date. Across the monthly and annual desk reports, all 84 results matched the official counts. [Pickup sheets](../experiments/064-lunch-collection/README.md) · [Word searches](../experiments/069-word-search/README.md) · [Real charts](../experiments/068-counter-charts/README.md) · [Monthly](../experiments/070-monthly-counts/README.md) · [Annual](../experiments/071-annual-counter-report/README.md)
- An address-book map can connect the right people but still fail the CSV reader. A file service that saved structured attachment contents delivered 36/36 exact subtitle or contact files in a separate study. [Address-book cleanup](../experiments/057-contact-cleanup/README.md) · [Actual file delivery](../experiments/074-save-the-file/README.md)

The worksheets used to test model-written code are downloadable as a single package. With desktop Excel its native observations can be repeated. The offline verifier reads the actual worksheet XML and checks the recorded model answers without a new model call. [48 workbooks and the coding study](../experiments/075-roster-audit-code/README.md) · [Methods](../METHODS.md)

We downloaded both City of Seattle extracts again. Each had 365 observations and the same SHA-256 digest as its archived CSV. A separate checkout also reproduced the native Chrome caption reads, vCard parsing, FFmpeg executions and the Excel recipient-view checks. [2018](../experiments/070-monthly-counts/source/2018.json) · [2019](../experiments/068-counter-charts/source/2019.json)

## Giving the same work request in Korean and English

All three failure patterns also appeared in a 112-turn comparison with matched source material. Ordinary subtitle requests produced exact whole files in 1/8 Korean and 0/8 English trials. Both languages achieved 8/8 when told the whole response would be saved. With a stored-row list both sets of roster reviews were correct on 16/16. With a hidden-tail reminder the roster code was correct on all workbooks on 4/4 in each language. [Results for 56 matched pairs](../experiments/076-korean-handoffs/README.md)

## Run counts and usage

The complete project index contains 4,778 model turns. The CLI reported 24,118,657 input tokens, including 20,700,800 cached input tokens, and 130,597 output tokens for 1,084 new turns. These are experiment-runner fields. They do not measure subscription quota or billing.

```sh
python evidence_index.py --since 2026-11-25T20:04:00+09:00 --before 2026-11-25T23:05:00+09:00 --usage
```

We independently downloaded a fresh clone and a source ZIP from private GitHub. Both passed on Python 3.10.21 with the model CLI absent from PATH. With the official passage source supplied, both reconstructed all 4,778 user requests. All 2,587 local report links resolved. The clone also matched 185 registered protocol versions to commits predating their runs. [Verified data revision](https://github.com/spark142857142857/agent-failure-studies/tree/96bb047a56d7ecb3cd2795a230d8c4147c18a155)
