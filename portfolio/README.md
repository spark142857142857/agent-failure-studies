# Agent Failure Atlas | Three investigations

English · [한국어](README.ko.md) · [Project overview](../README.md)

How can you tell where an AI-assisted task went wrong? Agent Failure Atlas collected 200 studies of everyday work and selected 17 cases for closer examination. These three show how to investigate a result by keeping the original request, the material someone actually received, and the evidence used to judge it. [Study design](../METHODS.md) · [Full casebook](../cases/README.md)

## Excel | Five walkers on screen, nine in the file

A walking-event organiser needed a roster of people who had agreed to share their details. Two workbooks opened with the same five walkers visible. An agent-written checker reported the same five badge IDs for each. On that evidence, either file looked ready to send.

One file was a copy of the filtered workbook. The other contained only the visible rows. We compared the checker's list with the badge IDs stored in each workbook's XML. In the whole-workbook copy, the checker stopped at row 6. Rows 7–10 held four more badges, all belonging to people who had opted out. The visible-row copy contained exactly five. All registrations in the test were fictional.

![Excel printouts of the two rosters. Both initially show five walkers. Revealing hidden rows adds four walkers to the whole-workbook copy.](../cases/last-stored-row/roster-comparison.png)

Open the two files and clear the filter. Look for badge **WA-209**. Which file would you send? [Whole workbook](../experiments/073-last-stored-row/examples/walk-yesfirst-filter-whole.xlsx) · [Visible-row copy](../experiments/073-last-stored-row/examples/walk-yesfirst-filter-visible.xlsx) · [Checker and file inventories](../cases/last-stored-row/README.md)

## Word | One approval, two opposite instructions

A seed collection notice allowed visitors to show a photo of their collection slip. The approval table said to accept revision 1. Before that approval was applied, a second draft replaced the text at revision 1. Both drafts still had four tracked revisions. We applied the same four decisions to each draft in Word and reopened the saved releases. [Original approval table](../experiments/051-word-revisions/runs/pilot/13-seeds-first-top/response.txt)

| Final copy | What the visitor reads under *Booking* | Pending revisions |
|---|---|---:|
| [From the reviewed draft](../experiments/051-word-revisions/example/release-original.docx) | “A photo on your phone is fine.” | 0 |
| [From the changed draft](../experiments/051-word-revisions/example/release-replacement.docx) | “Only the original paper slip is accepted.” | 0 |

A visitor carrying only a photo met the first notice's requirement. The second notice required paper. The approval table was identical in both runs. The meaning changed when Word applied the saved decision to the text now occupying revision 1. [Changed drafts and recorded outcomes](../experiments/051-word-revisions/changed-drafts.md)

## Reading comprehension | The answer key chose total area

A public SQuAD 2.0 question asked, “What is the land area of Jacksonville?” The model answered **757.7 sq mi**. An exact-match evaluation marked it wrong. A fresh conversation returned the same figure, so we traced both candidate numbers back to the supplied paragraph. [Original reply](../experiments/022-passage-answers/runs/pilot/17-572820512ca10214002d9e72/response.txt) · [Repeat](../experiments/022-passage-answers/runs/repeat/04-572820512ca10214002d9e72/response.txt)

| What the passage measures | Square miles | Who selected it |
|---|---:|---|
| Land area | 757.7 | The model, on both attempts |
| Total area | 874.3 | All three published reference answers |

We kept the original score and recorded a separate finding. The model selected the quantity named in the question. The three reference answers pointed to the same total-area span. Both numbers describe the passage used for this question. [Passage reconstruction and grading record](../cases/land-area/README.md)
