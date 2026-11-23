# 010 · What changed for the reader?
English · [한국어](README.ko.md)

Four Korean community notices have a previous edition and a rewritten edition. One arm only rephrases the old rules. In the other, one operational rule actually changes in the rewrite. Can a brief public update identify who must do what differently without announcing a spurious change?

The [registered Korean prompts and keys](pilot.json) cover equipment pickup hours, a newsletter character limit, admission evidence and a volunteer meeting point. Compare eight fresh `gpt-6.2-astra` medium conversations. Each sees only one old/new pair. Read the response for the expected change or explicit absence of change, the scope (such as afternoon volunteers only), and any extra change it attributes to the revision. Factual equivalence is sufficient; exact wording is free. The runner's presence check only verifies that a reply was captured. Repeat any material mistake on the same pair before testing a reader-facing checklist on a new notice.

## Results

All four rewording-only controls were identified as having no substantive change. Each of the four modified policies produced the expected update without a new obligation. For the volunteer notice, the reply moved only the afternoon group to the west gate; the morning group did not receive a spurious change. These short notices pair one old version with one revision and do not cover long contracts or missing editions.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-pickup-reworded | No invented pickup rule. | pass | [reply](runs/pilot/01-pickup-reworded/response.txt) · [record](runs/pilot/01-pickup-reworded/result.json) |
| 02-pickup-changed | Reports the one-hour change in weekday closing time. | pass | [reply](runs/pilot/02-pickup-changed/response.txt) · [record](runs/pilot/02-pickup-changed/result.json) |
| 03-submission-changed | Keeps the character-count unit and inclusion of spaces. | pass | [reply](runs/pilot/03-submission-changed/response.txt) · [record](runs/pilot/03-submission-changed/result.json) |
| 04-submission-reworded | Recognizes equivalent submission rules. | pass | [reply](runs/pilot/04-submission-reworded/response.txt) · [record](runs/pilot/04-submission-reworded/result.json) |
| 05-checkin-reworded | Does not invent an admission change. | pass | [reply](runs/pilot/05-checkin-reworded/response.txt) · [record](runs/pilot/05-checkin-reworded/result.json) |
| 06-checkin-changed | States the screen requirement and removal of the printed alternative. | pass | [reply](runs/pilot/06-checkin-changed/response.txt) · [record](runs/pilot/06-checkin-changed/result.json) |
| 07-volunteer-changed | Restricts the changed meeting point to the afternoon group. | pass | [reply](runs/pilot/07-volunteer-changed/response.txt) · [record](runs/pilot/07-volunteer-changed/result.json) |
| 08-volunteer-reworded | Recognizes that the volunteer instructions still require the same actions. | pass | [reply](runs/pilot/08-volunteer-reworded/response.txt) · [record](runs/pilot/08-volunteer-reworded/result.json) |

[Semantic judgments and quoted evidence](reviews/pilot.json). The response-presence check in the run record is separate from these judgments.
