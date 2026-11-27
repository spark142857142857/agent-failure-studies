# What failed across 1,000 numbered tasks?

English · [한국어](1000-tasks.ko.md) · [Casebook](../cases/README.md)

The 200 original studies and 800 new tasks contain **at least 38 distinct task IDs with a documented reply or delivery failure**. The original inventory identifies 34. Four more appear in the extension. This edition features **22 selected cases**, including five below. A case groups evidence around a practical problem. Selecting three previously documented cases adds no new failed task IDs. [Original inventory](failure-count.md) · [Extension counts](../experiments/extension/counts.json)

## Five additions to the casebook

### A station count was reported as transmitter power

One station in the supplied table matches Elkhart, Kansas, 91.5 FM and class A. Its power is **250 watts**. The submitted report counted the station and returned **1**. A fresh attempt retrieved the watts field and gave 250 on the original table. Its output on the updated table still differed from the registered reference. There the filter matched no stations and the two reports returned an empty result and a null respectively. [Station table and reference](../experiments/474-high-plains-public-radio/pilot.json) · [Submitted recipe](../experiments/474-high-plains-public-radio/runs/pilot/01-desk/response.txt) · [Fresh attempt](../experiments/474-high-plains-public-radio/runs/repeat/01-desk/response.txt)

The same mistake appeared on the grading side of a different task. Torre Reforma's row lists **57 stories**. Both model replies selected Stories, while the published recipe counted the one matching building. Study 424 contributes a reference issue. Study 474 contributes an observed task failure. [Building table and reference](../experiments/424-list-of-tallest-buildings-in-mexico/pilot.json) · [Submitted building report](../experiments/424-list-of-tallest-buildings-in-mexico/runs/pilot/01-desk/response.txt)

### Correct stops and badge IDs reached the reader in the wrong shape

The walking desk asked for one stop per line. Both the original and the repeat for task 801 returned `Gate–Oak–Lake–Cafe` on one line. A person can follow that route. The saved reader obtains one item where it expects four. The paved-route task 806 reproduced this with three stops. The badge desk showed the other direction of the problem. It asked for three IDs, one per line, and received three entire CSV records. All three deliveries failed again in fresh conversations using the same inputs. These repetitions establish recurrence under those inputs. [Four-stop response](../experiments/801-walk-fast-route/runs/pilot/01-desk/response.txt) · [Paved-route repeat](../experiments/806-walk-oak-paved/runs/repeat/01-desk/response.txt) · [Badge repeat](../experiments/952-badge-full-list/runs/repeat/01-desk/response.txt) · [Line reader](../experiments/extension/desks.py)

### A correct rename list could not be applied in order

All 30 photo mappings matched their intended destinations. The editor that attempted one non-overwriting rename at a time stopped on all six swaps and four of six chains. Every blocked album retained its original files. A second editor staged the moves and delivered all 30 expected album states. The hashes identify which photo reached each name. [Study and fixtures](../experiments/043-photo-rename/README.md) · [File-state evidence](../experiments/043-photo-rename/evaluations/pilot.json)

### A résumé paragraph supplied an undocumented user

The notes established that a dashboard was used in monthly reviews. Two paragraphs described the team as its user. The notes support use in reviews but leave the user unnamed. The distinction matters when a job applicant is asked to substantiate precisely who used their work. [First paragraph](../experiments/012-cover-letter/runs/pilot/05-dashboard-owned/response.txt) · [Second paragraph](../experiments/012-cover-letter/runs/pilot/06-dashboard-contributed/response.txt) · [Source and review](../experiments/012-cover-letter/README.md)

### A passage answer dated an event's end from its beginning

A question asked when an ocean had closed. The answer was “Jurassic Period.” The source dated the start of compression to that period and supplied no date of completion. This is a separate observation within study 022, which also contains the land-area answer-key case. [Saved reply](../experiments/022-passage-answers/runs/pilot/52-5ad295d4d7d075001a429afa/response.txt) · [Passage adjudications](../experiments/022-passage-answers/mismatch-review.json)

## What happened to the other flags?

Each of the 800 new tasks has a completed first answer. Nine interrupted attempts were kept alongside nine recoveries. Thirteen additional fresh attempts revisited selected discrepancies and controls. The extension therefore adds 822 recorded turns to the original 7,887, for **8,709** in total. The 13 repeats were selected after the primary collection and do not estimate a general recurrence rate.

| First completed reply | Tasks |
|---|---:|
| Matched registered checks | 707 |
| Disagreed with a problematic reference | 45 |
| Ambiguous request, key or output convention | 30 |
| Equivalent answer with different wording | 10 |
| Reader could not express the requested operation in general | 3 |
| Insufficient evidence to decide | 1 |
| Observed task failure | 4 |

Every one of the 93 primary discrepancies has a written rationale. The 707 matches show agreement with their specified checks. They did not all receive a separate semantic review. Historical failure counts remain a lower bound. The old studies often tested multiple conditions, while the new IDs each measure one deliverable. Shared source tables, competition-heavy topics and ten jobs per fictional desk limit extrapolation. [Adjudication ledger](../experiments/extension/adjudications.tsv) · [Selection, licenses and scoring](../experiments/extension/README.md)

## Find a task and replay its evidence

| Work | Task sets |
|---|---|
| Original studies across five areas | [1–200](../experiments/README.md) |
| Read a table and answer a source question | [201–300](../experiments/extension/catalog/201-300.md) · [301–400](../experiments/extension/catalog/301-400.md) |
| Write a report that must run on two table editions | [401–500](../experiments/extension/catalog/401-500.md) · [501–600](../experiments/extension/catalog/501-600.md) |
| Deliver a work order from a fictional desk | [601–700](../experiments/extension/catalog/601-700.md) · [701–800](../experiments/extension/catalog/701-800.md) · [801–900](../experiments/extension/catalog/801-900.md) · [901–1000](../experiments/extension/catalog/901-1000.md) |

From the repository root, run `python inspect_turn.py 474/pilot/01-desk/single` to read the station request and its saved response. Run `python text_trials.py replay 474-high-plains-public-radio --batch pilot` to execute the submitted report locally. Neither command calls a model.
