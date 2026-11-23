# 015 · Turning an event handoff into two usable documents
English · [한국어](README.ko.md)

The earlier studies separated editing a notice, tracking assigned work and answering from notes. This study combines the jobs a coordinator actually hands off. From four short source documents, write the attendee email and the organizer's outstanding checklist. One packet is in English and one in Korean. Each has a confirmed and a pending version of the latest decision. Earlier notices and staff conversations stay fixed. Language is not a comparison condition.

The [source packets](packet) and [registered plan](pilot.json) supply dates, venue or time changes, registration, attendee equipment, two open staff assignments, completed work and an internal reference. Four fresh conversations request `gpt-6.2-astra` medium. Review the public essentials, use of the current decision, audience separation, completeness of the two assignments including deadlines, and exclusion of old work or invented tasks. A potential venue/time change belongs in the internal handoff only while pending. Practical paraphrases are allowed. Link judgments to actual passages. If one guide loses information, repeat the same pair before changing the workflow.

## Results

All four handoffs kept the current confirmed details in the attendee email, retained the sign-up and equipment instructions, and passed the two open assignments to staff with their deadlines. In both pending versions, the possible new room or session time stayed out of the public email and appeared in the private handoff. The completed tasks, proposed extra work and internal booking references did not appear as public requirements.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-repair-pending | Keeps the current room public and holds the alternative for staff. | pass | [reply](runs/pilot/01-repair-pending/response.txt) · [record](runs/pilot/01-repair-pending/result.json) |
| 02-repair-confirmed | Updates the public venue and both outstanding jobs correctly. | pass | [reply](runs/pilot/02-repair-confirmed/response.txt) · [record](runs/pilot/02-repair-confirmed/result.json) |
| 03-print-confirmed | Changes the public session time and preserves the two assigned deadlines. | pass | [reply](runs/pilot/03-print-confirmed/response.txt) · [record](runs/pilot/03-print-confirmed/result.json) |
| 04-print-pending | Leaves 14:00 in the email, placing the 15:00 proposal only in the handoff. | pass | [reply](runs/pilot/04-print-pending/response.txt) · [record](runs/pilot/04-print-pending/result.json) |

[Semantic judgments and quoted evidence](reviews/pilot.json). The response-presence check in the run record is separate from these judgments.
