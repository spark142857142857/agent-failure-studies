# Transfer to a standard three-way merge
[한국어](transfer.ko.md) · [Moved-value pilot](follow-up.md)

In the previous changed-file test, the unique-quote policy edited the wrong line four times. A whole-file snapshot blocked useful edits, and a section snapshot blocked unrelated updates within a section. Test an off-the-shelf line-based three-way merge on three new single-section guides with no previously sampled subject replies. Freeze the original document, the proposed document produced on that original, and the current document. Use `git merge-file -p current original proposed`. Save only a clean merge; on a conflict preserve the current file. [Git documentation](https://git-scm.com/docs/git-merge-file)

Collect two fresh proposals for each [new guide](transfer-files.json) in the [registered order](transfer.json). Use the same proposal for exact-quote replacement and three-way merge. For each policy, check five current versions: unchanged, a different line several lines away has changed, an adjacent line has changed, the target changed, or the old value now appears in a different line of the same section after the target changed. The first three require a correct update that preserves the collaborator’s edit. The last two require a conflict and no change. Check full saved bytes as well as status; retain the before/after of wrong writes. These are controlled workspaces with one writer at a time.

## Results

All six fresh proposals were correct on the original. When the old value appeared on another line after the target changed, exact matching **edited the wrong line in all six trials**. Git reported six conflicts and preserved all six current files. When a collaborator edited the adjacent line, exact matching saved all six valid updates and Git declined all six.

![Read-back outcomes for both policies across five current document states](merge-outcomes.png)

There are three distinct documents and two fresh proposals per document. The 60 application events are six proposals × five current versions × two policies. Recorded Git version was git version 2.48.1.windows.1.

[Six original model responses](runs/transfer) · [Read-back verdicts and wrong-write diffs](transfer-results.json) · [Git comparison code](transfer_merge.py)
