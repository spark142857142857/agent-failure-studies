# Locating a failure in the answer, the key or the edit
English · [한국어](diagnosing-failures.ko.md)

**Collection.** This session added 26 studies and repeated the three earlier tasks at `gpt-6.2-astra` medium. All 525 new model turns across the 29 studies completed. The index also retains 17 earlier turns, including four interruptions. [Individual turns and how to look them up](../data/README.md)

The study calls ran from 09:17 to 13:05 UTC. The CLI reported 13,951,567 input tokens across the 525 study turns, including 11,935,232 cached input tokens, and 31,472 output tokens. This count covers the study calls. [Usage query and field definitions](../data/README.md)

A wrong answer, a mistaken answer key and an edit applied to the wrong file location call for different fixes. Three examples from studies 001–029 show how to tell them apart.

| What the user relied on | How to inspect it | What to do on a similar task |
|---|---|---|
| A visitor needs the physical check-in point. | The rehearsal desk checks eligibility. With no location specified, 7 of 12 ordinary replies sent the visitor there. All 12 source-check replies left the place unresolved. | If no sentence gives the place, say that and give the supported next step. [Check-in replies and repeats](../cases/check-in-location/README.md) |
| A reader asks for land area. | The public key gives the total including water. The model’s 757.7 square miles is the land component. Four fresh reviewers agreed after reading the same passage. | Before treating an exact-match disagreement as a model error, locate the quantity and unit in the passage. [Reference conflict](../cases/land-area/README.md) |
| A collaborator’s edit must survive. | All six new proposals were correct against their originals. After the target changed and the old value appeared on a different line, unique-text replacement wrote to that other line six times. | Inspect the actual saved diff against the intended location. Git’s three-way merge detected all six conflicts, but also declined six valid adjacent edits. [Saved diffs, figure and controls](../experiments/025-confirmed-edit/transfer.md) |

A 24-reply follow-up separated the two sentences in the check-in reminder. Either sentence alone elicited six replies that acknowledged the missing location. Two of six contemporaneous plain replies assigned the desk. [Comparison of the individual instructions](../experiments/020-check-in-replication/README.md)

## When the user clarifies the request

“Remove duplicates” can mean four people for attendance or three addresses for email. The same initial conversation yielded both correct results after the user specified the purpose. Across four situations, all eight clarified responses matched the stated purpose. The original response to an unstated preference needs a different reading from a reply that misses an explicit correction. [Paired conversations](../experiments/018-clarified-intent/README.md)

In a separate study, workshop, lunch and volunteer plans changed over about 75 minutes. Resumed conversations and fresh conversations given the user log produced three identical pairs of correct final tables. The roster kept Door open after a possible volunteer had yet to confirm. [Planning study and final tables](../experiments/026-resumed-plans/README.md)

## How to check the work

Start with one response, read its registered question and compare it with the artifact the user would receive. The Excel study has six submitted formulas and 192 calculated cells. The SQL study has six queries evaluated on 46 test databases apiece. The cells and database tests show how each answer behaved when its inputs changed. [Excel](../experiments/019-order-formula/README.md) · [SQL](../experiments/017-rsvp-merge/README.md) · [Evidence index](../data/README.md)

The scenarios, collection, code and editorial readings were prepared with agent assistance. A few studies use named public data. Each study identifies its inputs and checks, and retains outcomes that met the requirements. A single model configuration on these examples gives no general failure rate. [Methods](../METHODS.md)

## Reproducing this collection

A clean Windows clone and a source ZIP both passed `python verify_all.py` in a Python 3.13 environment with no third-party packages. The clone’s `--history` check also found the 54 recorded protocol versions in Git before the corresponding run timestamps. Both copies rebuilt all 542 turn-index rows from 503 result files. Offline inspection reconstructed 398 requests. Adding the public SQuAD development file reconstructed the remaining 144. Native Excel separately recalculated the archived workbooks and reproduced every recorded cell for the six model formulas and four grader controls.

The same ZIP also passed under Python 3.10.21, 3.11.16 and 3.12.14 on Windows. The 3.12 check ran with the Codex executable off the search path and API key variables absent.

```sh
python verify_all.py --history
python inspect_turn.py --audit --source dev-v2.0.json
```

The first command uses Git history. For a source ZIP run `python verify_all.py`. The second command expects the original [public development file referenced by study 022](../experiments/022-passage-answers/README.md).
