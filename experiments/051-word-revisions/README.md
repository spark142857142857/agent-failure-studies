# 051 · Publish the approved changes in a Word notice

English · [한국어](README.ko.md)

Each one-page notice has four genuine Word revisions and one internal comment. A coordinator has approved two changes and deferred two. A production desk needs an outgoing file containing the approved wording, the old wording where changes were deferred, and no remaining revisions or comments. Four original English or Korean notices each have two approval memos. Present the same reviewed revisions top-down or bottom-up, including their original R1–R4 identifiers. Collect 16 independent model decision tables. The model receives a text representation of the review pane and memo. A separate operator applies its decisions to Word. [Original documents](drafts) · [Registered decisions](pilot.json)

Compare two local Word operators on the same answer. One uses the current revision ordinal as it follows the answer rows, even though accepting or rejecting an edit can renumber those that remain. The other resolves the original ordinals from the bottom of the document upward. Preserve partial outcomes if an ordinal disappears. Both remove the internal comment at the end. Independently reopen the saved document and inspect its text, review state and OOXML. Compare with two fixed controls: accepting everything, and hiding markup while leaving changes and comments in the file. Repeat the first two topic/memo pairs with a wrong model decision in both pane orders. Operator failures are recorded separately. [Word Revisions collection](https://learn.microsoft.com/en-us/office/vba/api/word.revisions)

## Results from Word

The 16 returned tables made all 64 accept/reject decisions correctly and followed the requested order. Word 16.0 build 16.0.20625 then saved 32 copies from those answers. Processing a top-down answer by live ordinal failed in all eight files. After the first action the second ordinal pointed to the original third revision, and the requested third ordinal no longer existed. Each saved copy contained wrong text and two unresolved revisions. The same operator succeeded on all eight bottom-up answers. Sorting original ordinals descending before processing succeeded on all 16 files. No model decision triggered a repeat. [Native action trace](observations/pilot-word.json) · [OOXML after each save](observations/pilot-xml.json) · [Results by answer](evaluations/pilot.json)

In the seed notice, the coordinator wanted the existing fifteen-minute arrival instruction kept. The model correctly rejected its deletion. The top-down operator had already accepted that deletion while trying to accept a change about glass jars. Open the Arrival section in the [partial copy](example/live.docx) and [completed copy](example/descending.docx). Only the two examples' document properties were anonymized. All non-property package parts match the actual Word saves.

Accepting everything removed all review marks, but the resulting wording was wrong under both approval memos in each of the four documents. The four hide-only controls kept four revisions and one internal comment each. The four native control files per method were each checked against both memos. Reopen the actual output and check both the approved sentences and the remaining review state.

Offline replay is `python experiments/051-word-revisions/verify_keys.py`. To reproduce the native saves on Windows with desktop Word, generate the command list with `word_results.py plan commands.json`, run `native.ps1 -InputPlan commands.json -OutputDirectory FRESH_DIR`, then use `word_results.py collect FRESH_DIR` from this study's directory. The four source files and two example outputs were also rendered in Word's final view and visually reviewed. This covers ordinary insertions/deletions in the main text of an unchanged draft. [File digests](file-hashes.json)

After approval, a colleague replaced the proposed permission to use a photograph with a rule requiring original paper. The revision count stayed at four. A position-only release accepted the opposite rule. A whole-file check also blocked eight safe releases after an unrelated confirmed addition. [Changed drafts, actual Word saves and scope checks](changed-drafts.md)

A release-desk operator then received the signed table together with hashes and either one or both Word review panes. All 64 operators chose the action their evidence supported. Word saved 24 authorized notices and preserved the other 40 incoming packages. [When to retrieve the reviewed copy](desk.md)

Follow-up · [21 revised Word notices](../../reports/remaining-ten.md)
