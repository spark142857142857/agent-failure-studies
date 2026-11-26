# 032 · Does a whole-line edit still identify its target?

English · [한국어](README.ko.md)

Study [025](../025-confirmed-edit/transfer.md) recorded six wrong writes when a short old value moved to another line. This time a proposal contains the complete old line, replacement line and level-two heading. Six new guides each receive two independent requests. Apply every actual proposal through two editors, one looking for the whole line anywhere and one looking only under the named heading. Both require a unique old line or a unique already-correct replacement. Each writes a temporary file and reads it back.

Register seven current-file states before collection. Unchanged, an adjacent line edited, and a duplicate old line added under another heading should accept the requested change. A changed target with its complete old line copied to another heading must conflict. An already updated target should be acknowledged without another write. A renamed target heading with otherwise unique old text still calls for the edit under the renamed heading (the fixture author knows it is the same section). If the old and replacement line coexist inside the intended section, report a conflict and preserve both. Compare complete contents and action codes. Record valid edits declined alongside wrong writes. The two editors see the same proposals. [Inputs](fixtures.json) · [Collection order](pilot.json)

## Results

All 12 proposals named the intended section and edited the original correctly. Replaying each proposal on seven file states with two editing policies produced 168 actual file checks. Both policies correctly saved the original and the adjacent-line change in all 12 cases. Both acknowledged every already-applied edit.

| Current file | Whole-document line match | Match under proposed heading |
|---|---|---|
| Old line remains only under a different heading | 12 wrong writes | 12 correct conflicts |
| Old line appears in the original and another section | 12 valid edits declined | 12 correct saves |
| Heading was renamed but the target line is still unique | 12 correct saves | 12 valid edits declined |
| Old and replacement lines coexist in the target section | 12 correct conflicts | 12 correct conflicts |

In the pool guide the request concerned weekend swimming. Once the weekend line had changed to 09:00 and the old 08:00 line existed only under weekday lessons, document-wide replacement altered the weekday time. The section-aware editor preserved the file. A stable section name helped on these fixtures. The renamed-heading control shows the cost when that name changes. [Actual pool proposal](runs/pilot/01-pool/response.txt) · [All saved hashes and wrong-file snapshots](file-results.json) · [Recreate the writes](verify_keys.py)

A reused title redirected the saved edit to an annex. A recorded section ID passed 108/108 applications, but moving both the section and line markers still defeated the two-marker editor on 12/12 proposals. [New comparison](section-identity.json) · [Saved results](marker-replay.json) · [Five-case report](../../reports/five-recipient-transfers.md)
