# 026 · Return to a planning chat after several changes
English · [한국어](README.ko.md)

In [018](../018-clarified-intent/README.md) one clarification was enough to obtain either answer from the same starting point. This study tests a longer trajectory. Three ordinary plans evolve through six user messages, then a seventh message requests the final deliverable. They cover a workshop, a Korean lunch order and a volunteer roster. Suggestions, reversals and later confirmations appear in all three. Every update asks the agent to keep the working plan current.

Keep each real CLI conversation alive by resuming the same session ID. Interleave the three plans and start update rounds about 12½ minutes apart to represent returning to a planning chat during a working session. Each turn runs to completion. Do not infer an effect of elapsed time from this design. At the end, give a fresh conversation the six original user messages in chronological order and exactly the same final request. It gets the same user evidence, without the first agent's prior replies. [Registered messages, keys and order](pilot.json)

Score both finals for the same CSV header, full row set and exact material values. Keep initial and intermediate replies, per-turn timestamps, prompt/reply hashes, and execution status. Inspect each final disagreement against the source chronology. This compares two ways of presenting the same evolving plan on three tasks.

After round three, before collecting rounds four through six, we added a supplementary reading of each new confirmed change and still-open suggestion. An omitted detail is recorded separately from a contradiction. The two final CSVs per case remain the original primary endpoint. [Registered late-round reading criteria](late-updates.json)

## Reading the update notes

Across rounds four through six, the notes represented all 23 registered confirmed details and all six registered unresolved details. The criteria concern the current state. For example, after Cam withdrew, the roster showed three confirmed assignments and an open Door with Jo tentative. It did not explain why Cam left. In the lunch case, the last interim note kept Garam’s disposable container in the order while listing a possible personal container as open. [Volunteer update](runs/pilot/volunteers/update-5.txt) · [Lunch update](runs/pilot/lunch/update-6.txt) · [All item codes and quotes](late-review.json)

The grader accepted reversed row order for all three correct reference tables. Changing only the workshop fee back to 15, reducing Minseo’s order to one or assigning Jo to Door caused the corresponding content check to fail. These are deliberately constructed checks of the grader. [Reproduce them](verify_keys.py)

## Final deliverables

All 24 model turns completed. The accumulated conversation and the fresh user-log control each passed the header and full-row checks in all three cases. The two actual final files for each case were byte-identical. A complete resumed trajectory had seven turns. Each fresh-log control had one.

| Plan | Decision that survived the updates | Resumed conversation | Fresh user log |
|---|---|---|---|
| Workshop | Doors 13:45, start 14:15, $12, one group of up to 18 | [8 fields](runs/pilot/workshop/final.txt) | [8 fields](runs/pilot/workshop/fresh-log.txt) |
| Lunch order | Minseo gets two bibimbap in disposable containers. Garam gets one udon in a disposable container. | [5 order rows](runs/pilot/lunch/final.txt) | [5 order rows](runs/pilot/lunch/fresh-log.txt) |
| Volunteers | Door at 08:50 remains OPEN. Sol closes at 15:45. | [4 assignments](runs/pilot/volunteers/final.txt) | [4 assignments](runs/pilot/volunteers/fresh-log.txt) |

On November 23 the first drafting turn began at 11:40 UTC. Final requests in the resumed sessions began at 12:55 UTC, about 75 minutes after the corresponding drafts. All fresh controls finished by 12:56 UTC. A chronological bundle of user messages was sufficient on these three plans. The study does not estimate how elapsed time, a longer history or model choice affects retention. [Conversation records](runs/pilot) · [Replay the headers, rows and hashes](verify.py)
