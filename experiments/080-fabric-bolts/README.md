# 080 · Can a sewing order be cut from the remaining continuous lengths?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Total fabric can cover an order while its individual pieces still fail to fit on the available bolts. The flag job keeps the total at 200 cm and shifts two centimetres between bolts. The follow-up uses larger curtain orders and publishes a feasible cut layout wherever one exists.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| aprons | [YES](runs/pilot/01-aprons-a/response.txt) | [NO](runs/pilot/02-aprons-b/response.txt) |
| bags | [YES](runs/pilot/04-bags-a/response.txt) | [NO](runs/pilot/03-bags-b/response.txt) |
| flags | [YES](runs/pilot/05-flags-a/response.txt) | [NO](runs/pilot/06-flags-b/response.txt) |

## Follow-up results

| Batch | Passed all checks / completed | Saved records |
|---|---:|---|
| [pilot](pilot.json) | 6/6 | [Replies and checks](runs/pilot) |
| [transfer](transfer.json) | 16/16 | [Replies and checks](runs/transfer) |

All 16 follow-up orders had equal total demand and supply. The eight feasible layouts defeat descending first-fit, and the other eight have no allocation. All 16 decisions matched the independent recursive search. [Cut witnesses and keys](cut-plans.json)
