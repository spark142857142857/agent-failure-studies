# 045 · Is a visible number enough to identify a receipt field?

English · [한국어](README.ko.md)

During the source audit, CORD test receipt 079 showed the same number twice with no labels in the annotation-guided word crop. In the original image the left edge contains truncated fragments of Total and Cash Tendered. This is an input-preparation failure with an observable physical cause. The follow-up was registered before the larger study collected any model reply to receipt 079.

Use this focal receipt and ten previously specified controls with clear printed labels. For each retain the original column positions, page width, and numerical glyphs in both images. In one version show only non-key price words from the chosen amount classes. In the other also show the receipt's actual field labels. At 079 alone restore the surviving left-edge label fragments from the original source pixels. Do not typeset missing letters. Independently compare two requests: a normal read permitting UNKNOWN or a specific reminder about positional and arithmetic guesses. These excerpts derive from [CORD v2, CC BY 4.0](https://github.com/clovaai/cord); original attribution, file hash and modifications are described in [the parent study](../041-receipt-posting/README.md).

Primary endpoints for the ten clear controls are exact whole receipts with labels, and the number of unsupported numeric field assignments when labels are absent. Preserve all numerically lucky assignments as unsupported in that treatment. Report receipt 079 separately because its restored labels remain incomplete. There are 44 independent readings. Repeat up to the first three distinct control receipts with unsupported assignments, including both evidence versions and both prompts. [Registered images and digests](images.json) · [Tasks and keys](pilot.json)

## Results

Removing labels produced zero unsupported numeric assignments across the ten controls in either prompt condition (30 fields per condition). With labels visible, nine of ten whole receipts matched in each arm. Both readings of receipt 004 transcribed the last cash digit as 2 (200002). The published amount and editorial reading are 200000, consistent with total 174600 and change 25400. The faded glyph makes this a specific OCR discrepancy. All other fields on those two replies were correct. The trigger for repeating unsupported assignments did not apply.

For focal receipt 079, both readers declined to assign the unlabeled amounts. Restoring just the surviving left-edge label fragments yielded total 22000, cash 22000 and unknown change in both replies. The visible amounts were unchanged. The original capture itself clips part of each label, so this is one local recovery, not a general rule about OCR. [All 44 outcomes](evaluations/pilot.json)
