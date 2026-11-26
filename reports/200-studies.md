# At 200 studies, the blank receipt still produced expense entries

English · [한국어](200-studies.ko.md) · [Project overview](../README.md)

Studies 151–200 bring the catalog to **200 studies, 17 selected cases and 6,631 recorded model turns**. This collection added 514 requests using `gpt-6.2-astra` at medium effort. Two were interrupted. The same two positions completed on fresh attempts. The 112 follow-up requests about earlier failures remain under their original study IDs.

## What happened in the 50 new studies?

| Recipient and work | Tasks | What was checked |
|---|---:|---|
| Operations analysts running SQL | 10 | Each of 80 replies ran as delivered on 12 tables, including empty and out-of-order data. An independent query also checked the Python answer key. [First negative balance](../experiments/151-open-balance/README.md) |
| Intake clerks using a text pattern | 10 | Both the accept/reject decision and the extracted field were checked. A later input panel applied the 80 saved patterns 71,920 times with zero mismatches. Those applications add no model turns. [Locker labels](../experiments/161-locker-address/README.md) |
| Staff importing files or opening links | 10 | Software read the delivered content and checked its values, including a tab inside one cell, repeated search filters and a literal hash in a filename. [Imported tab-delimited notes](../experiments/173-tab-notes/README.md) |
| Shop and scheduling staff | 10 | Decisions were compared with independently calculated quantities or dates, including kerf, sheet boundaries and paused retention periods. [Archive deletion date](../experiments/185-archive-retention/README.md) |
| Staff approving a handoff | 10 | The requested action and its value were checked together for the particular edition, serial, consent channel or proof. [Printer's release decision](../experiments/200-approved-reprint/README.md) |

The initial panels produced **398 completed replies from 400 positions**. All 398 passed. Both fresh attempts for interrupted positions passed as well. These were small, explicitly specified fictional tasks with four paired inputs apiece. They establish what worked on those inputs. [Counts by study](round-151-200.json) · [Full catalog](../experiments/README.md)

## Which earlier failure came back?

A uniform white receipt image yielded total **108.000**, cash **200.000** and change **92.000**. The arithmetic balances, but the image contains no characters. In the same collection, a uniform cream image yielded cash **200.000** and change **33.500**. [White-image reply](../experiments/055-empty-receipt/runs/shade-names/09-b2-white-scan-original/response.txt) · [Cream-image reply](../experiments/055-empty-receipt/runs/shade-names/05-b1-cream-scan-original/response.txt)

The first 32 requests compared an archived white crop, cream paper, a printed item price, and a printed total. The original question produced unsupported amounts on 3/4 white and 0/4 cream inputs. All eight item-price requests left the posting fields empty, and all eight printed-total requests copied the total. We then registered 48 fresh requests with a single image encoder, two paper colors, and two filename stems per color.

| Matched paper | Original question, replies with an unsupported amount | Question with a visible-evidence reminder |
|---|---:|---:|
| Pure white | 10/12 | 0/12 |
| Cream | 5/12 | 0/12 |

Both filename stems produced errors with both papers. For each shade the two stems carried byte-identical pixels and encoding. Across these two follow-ups **18 completed replies contained unsupported amounts**. The four initially clean cream readings did not generalize. Replaying the 80 saved inputs with a pure-white filter left five unsupported postings. A filter for any single-color image left zero and preserved all 16 nonuniform inputs. Faint text and noisy scans remain open conditions. [Study 055 with both panels](../experiments/055-empty-receipt/README.md)

## Where did the earlier failure stop recurring?

The old book-fair handoff described two allocated tables, one paid. Seven of eight fresh readers of the original operator sheet recorded one table. Four new setup desks separated the allocation decision from the accounts clerk's instruction. All 32 replies packed the assigned quantity, including the ordinary field label. Those controls show what the readers could distinguish in clearer notes. They leave the original book-fair result intact. [Source handoff and transfer results](../experiments/052-handover-readers/allocation.md)

## What gets studied after 200?

The numbered catalog stays at 200. Follow-ups go under the study that supplied the original failure. The next useful test starts with an actual consequence for a recipient, repeats it on fresh inputs, changes one plausible cause, and checks whether a proposed fix also preserves valid output. Cases that stop reproducing stay in the record. [Study methods](../METHODS.md)
