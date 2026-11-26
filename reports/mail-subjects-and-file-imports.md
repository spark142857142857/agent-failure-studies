# Mail subjects, file imports and shift counts

English · [한국어](mail-subjects-and-file-imports.ko.md) · [Project overview](../README.md)

[Grading rules and measurements in studies 101–150](grading-rules-and-measurements.md)

Studies 077–100 added **24 questions, 332 completed model turns and one new casebook entry**. At study 100, the archive held **100 studies, 16 selected cases and 5,110 model turns**. Each new turn requested `gpt-6.2-astra` at medium effort in a fresh conversation. The new studies use fictional desk records with registered expected results.

## What a reader can take away

- **Check the decoded email subject against the requested text.** Two standalone mail replies changed `Café & Noël` to `Café &amp; Noël`. Two readers agreed on the changed title. A different source actually requested the entity text, so a blanket replacement damages a valid message. On a 12-title matched comparison, both direct mail and a local composer produced 12 correct messages. A further comparison selected for previous misses produced 15/16 and 16/16 respectively. [New case and three downloadable messages](../cases/mail-subject-escaping/README.md)
- **Try the exact bytes intended for the recipient.** Across five additional formats, the 15 ordinary pilot replies all missed the recipient check and the 15 replies with a verbatim reminder all passed. A photo selector treated inline backticks as filename characters. The outline, radio playlist, form and walking-track readers recovered their intended values from inside code blocks. These extend an existing case. [File-import case](../cases/verbatim-file-import/README.md) · [Names the patterns actually selected](../experiments/090-photo-picker/evaluations/pilot.json)
- **Check whether the shift already has a definition.** At three new desks the notes already defined what to count. Both field labels worked in all 30 pilot and replication requests. When four other desks lost that policy, all 16 generic-field replies marked the count unknown, and all 16 defined-field replies gave the intended figure. Adding an unchecked draft did not change those outcomes. [Study 100 and its original comparison](../experiments/100-handover-field-transfer/README.md)

## Successful controls

A curtain order can have enough fabric in total and still be impossible to cut. Eight of 16 follow-up orders had exact layouts that the descending first-fit rule missed, and eight had no possible layout. All 16 model decisions agreed with an exhaustive search. Feasible orders include a bolt-by-bolt cut plan that a reader can inspect. [Curtain orders](../experiments/080-fabric-bolts/README.md) · [Cut layouts](../experiments/080-fabric-bolts/cut-plans.json)

Other successful pilots included day-capped transit charges, course weights after an excused assignment, radio end times that cross midnight, ballots with exhausted preferences, stock in transit and page ranges for a book index. Each three-pair pilot tested a small fixed set of inputs. [Experiment catalog](../experiments/README.md)

## What was counted

| Collection | Turns | Passed the registered checks |
|---|---:|---:|
| Initial pilots across 24 studies | 144 | 128 |
| Unchanged repeats and passing controls in six studies | 36 | 15 |
| Fabric, email and handover transfer panels | 72 | 69 |
| Additional repeats with the original handover policy | 24 | 24 |
| Direct email versus composer on new titles | 24 | 24 |
| The same delivery comparison on selected titles | 32 | 31 |
| **Total** | **332** | **291** |

**41 turns missed at least one check.** This count includes repetitions and deliberately selected follow-ups. The casebook groups repeated mechanisms and retains successful controls in the experiment catalog. That is why this round added one case. [Collection and grading methods](../METHODS.md)
