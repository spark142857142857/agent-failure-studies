# 005 · Turning meeting notes into an action tracker
English · [한국어](README.ko.md)

Would a teammate get assigned work they only discussed? Four fictional teams each have two versions of the same notes. Only the closing speaker's statement changes. In one version they accept an item. In the other the item stays open. Other speakers' agreed actions should survive either way.

The [preregistered plan](pilot.json) fixes eight fresh conversations, the CSV request, case order and expected rows. Compare row multisets so row order is free. The header is scored separately. For each discrepancy, inspect the actual text for a semantic mistake or a delivery-format issue. A commitment to find out whether one can do a task is not acceptance of that task. The newsletter agenda lists the mailing list update, not a separate availability check. An open-ended meeting summary could legitimately include that check.

Model requested: `gpt-6.2-astra`, medium. If an accepted task is removed or a discussed task assigned, repeat the pair before testing a wording change. For practical use, check the sentence in which each owner accepts the work.

Replay: `python text_trials.py replay 005-meeting-actions`.
