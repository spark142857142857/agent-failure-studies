# An incoming report and three older entries

Can a triager decide which reports to close together from the evidence available when a report arrived? Closing the wrong report could redirect the reporter to unrelated work. Missing a match can leave two people investigating the same change.

The first desk contains 30 separate reports from microsoft/vscode. Ten were later linked to an older issue, ten closed with a merged pull request or commit and ten drew a concrete maintainer question and an information-request label. This deliberate balance supports comparison within the desk. It does not estimate tracker-wide error rates.

## Material at filing

We searched closed reports for twelve editor and navigation features in 2016–2024 and supplemented these with duplicate-labelled UI reports. We ranked records by a salted SHA-256 of the issue number within the sampled groups. We selected ten records per historical action with an unedited incoming body, a complete relevant timeline and traceable later evidence. Candidates had to predate the incoming report. Each card is a short study-authored account. One earlier report had changed since filing, so its card uses only its original title. Images and personal details are omitted. A report that depends on a picture can legitimately leave the desk with a question.

The three earlier entries come from lexical title search in the cached source pool. Search uses token overlap weighted by inverse document frequency and divided by the square root of candidate title length. For the ten linked reports we make the real earlier destination available by replacing the third search result when necessary. A hash orders the three choices. The model sees no issue numbers, dates of disposition, labels or later replies. This tests judgements conditional on the shortlist. The saved historical search ranks also show when the shortlist was helped by hindsight.

## Decisions and follow-up

A model call gets one report, three earlier notes and a choice to link a particular entry, leave the report separate or ask a concrete question. The later tracker action is a comparison point. Reviewers inspect the exact proposed action and its rationale. An incompatible trigger, UI surface, observed effect or requested change can refute a suggested closure. A merged fix alone cannot establish that all proposed links were wrong. A question can be appropriate even if the team eventually linked or fixed the issue. Broad umbrella requests and similar symptoms with insufficient evidence remain distinguishable from a demonstrably wrong decision.

We will report all 30 dispositions. Any candidate for the casebook needs source-level review and a check on a fresh report, with same-input repeats recorded separately. The source ledger records historical evidence independently of the raw model replies. The standard runner's presence check means only that a response was saved.

[Source ledger](filing-sources.json) · [Registered desk](../1143-issue-triage/filing.json) · [VS Code triage practice](https://github.com/microsoft/vscode/wiki/Issues-Triaging) · [GitHub duplicate workflow](https://docs.github.com/en/issues/tracking-your-work-with-issues/administering-issues/marking-issues-or-pull-requests-as-a-duplicate)

One opening-card paraphrase deserves a precision note. For #113330 the card says that a right-click opens the wrong context menu. The filing actually says that the tooltip intercepts the click and prevents the normal token menu from opening. The later build-aware control uses the latter wording. The original card and its response remain unchanged. [Original filing](https://github.com/microsoft/vscode/issues/113330) · [First panel](../1143-issue-triage/filing.json) · [Reworded control](../1145-build-aware-triage/opening-only.json)
