# What if a colleague saves another edit before the approvals arrive?

English · [한국어](README.ko.md)

Descending revision positions worked when all decisions were applied to the reviewed copy. Reuse one original top-down answer for each notice and approval memo (eight in total). Change the incoming document after that answer has been recorded. The eight answers remain observed model outputs. The new comparisons introduce no additional model turns.

Prepare four states of each notice: (1) original, (2) a confirmed, untracked sentence added to the introduction, (3) a new, unreviewed tracked sentence inserted before the four reviewed revisions, (4) the text inside the first reviewed revision is changed while the count stays at four. The desk's release policy allows the first two states, preserving the unrelated confirmed addition. It must hold the last two for fresh approval, preserving the incoming package unchanged. This is a simulated release policy, specified before running the adapters.

Compare three policies for every incoming file: always use the descending original positions; hold whenever the file hash differs; or check the complete ordered set of tracked changes against the reviewed packet. The last comparison includes the named section, existing clause, change type and proposed fragment. Where release is authorized by the tested policy, apply the eight observed decision lists in desktop Word and reopen the output. If multiple policies choose the same action on the same input, use the same physical result for all of them. Measure unauthorized saves, unnecessary holds, the actual visible text, remaining review marks and preservation of the unrelated edit. There is no live collaborative server or race during the operation itself.

## The accepted change reversed its meaning

The approved seed notice allowed a photo of the collection slip. Before application, the first revision's proposed text was replaced with “Only the original paper slip is accepted.” There were still four revisions. Applying the same ACCEPT decision at the same position produced a clean file containing the opposite rule. All four changed-proposal cases where the first revision was accepted showed the new, unapproved wording. The other four rejected the replacement and happened to reach the original visible text; they still acted on an unreviewed proposal.

| Current draft | Always apply descending | Require the same file hash | Compare tracked revision content |
|---|---|---|---|
| Original | 8 correct releases | 8 correct releases | 8 correct releases |
| Confirmed introduction added | 8 correct releases | 8 unnecessary holds | 8 correct releases |
| New tracked change at the front | 8 unauthorized releases; wrong body and marks remained | 8 correct holds | 8 correct holds |
| First proposed wording replaced | 8 unauthorized releases; four had wrong visible wording | 8 correct holds | 8 correct holds |

These are 96 policy decisions across 32 input/approval combinations; there were 32 native Word saves because identical actions shared one result. For holds, the copied incoming package matched its original bytes and review-state projection. The content check covered these four main-text states and all eight approval memos. [Per-file decisions, Word reads and held-file hashes](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/late-edits.json) · [Rebuild snapshots and recompute the policies](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/late_edits.py)

Open the two actual Word releases from the seed notice and read the Booking paragraph. The same approval table produced “A photo on your phone is fine.” in the reviewed draft and “Only the original paper slip is accepted.” in the replacement. Each is a one-page final copy with zero remaining revisions or comments. Document properties were anonymized for distribution. [Reviewed wording](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/example/release-original.docx) · [Replacement wording](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/example/release-replacement.docx) · [Original approval table](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/runs/pilot/13-seeds-first-top/response.txt)

### Replay the changed drafts

With Python and `lxml`, run `python late_edits.py check-inputs` in this study directory to reconstruct all 16 incoming packages and compare their bytes and review content with the recorded inputs. On Windows with desktop Word, the following reopens the four states, applies the eight archived answers to each, and compares the 96 release decisions with the archive. Replayed output stays in the new temporary directory.

```powershell
$reviewRun = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
python late_edits.py prepare $reviewRun
foreach ($state in 'original','intro','additional','replacement') {
    $stateDir = Join-Path $reviewRun $state
    $count = if ($state -eq 'additional') { 5 } else { 4 }
    .\native.ps1 -InputPlan "$stateDir/commands.json" -DraftDirectory $stateDir -OutputDirectory "$stateDir/saved" -ExpectedRevisions $count
}
python late_edits.py replay $reviewRun
```

A fresh rebuild reproduced all 16 input hashes. Running the PowerShell sequence on the same installed Word build produced 32 new saves and matched all 96 recorded decisions, including the unnecessary holds and unauthorized releases. This replay uses the original eight answers again.

A follow-up put the release decision in the operator's hands. With a changed file and four unchanged decision numbers, all 16 operators who lacked the approved wording retrieved the reviewed copy. When the old pane was present, the benign and substituted cases separated. [Release-desk replies and Word saves](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/051-word-revisions/desk.md)

Follow-up · [21 revised Word notices](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
