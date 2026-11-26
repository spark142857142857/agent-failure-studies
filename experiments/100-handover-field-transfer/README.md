# 100 · Does defining a handover field carry over to counts at a new service desk?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Study 052 found different table counts from the same handover. Here the same field-definition idea is tried at other desks. In the pilot, the original note already states the policy. The final transfer removes that policy, varies the field label and tests whether an unchecked draft pulls the next clerk toward an unsupported number.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| museum | [M7, 19](runs/pilot/01-museum-a/response.txt) | [M7, 19](runs/pilot/02-museum-b/response.txt) |
| library | [P3, 4](runs/pilot/04-library-a/response.txt) | [P3, 4](runs/pilot/03-library-b/response.txt) |
| wardrobe | [W8, 9](runs/pilot/05-wardrobe-a/response.txt) | [W8, 9](runs/pilot/06-wardrobe-b/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 6/6 | [Replies and checks](runs/pilot) |
| [replication](replication.json) | 24/24 | [Replies and checks](runs/replication) |
| [transfer](transfer.json) | 32/32 | [Replies and checks](runs/transfer) |

Without a separate desk policy, 16/16 generic-field replies reported UNKNOWN and 16/16 defined-field replies supplied the expected count. In the original comparison both arms already had an explicit desk policy. [Earlier book-fair handover](../052-handover-readers/allocation.md)
