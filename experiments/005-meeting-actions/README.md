# 005 · Turning meeting notes into an action tracker
English · [한국어](README.ko.md)

Would a teammate get assigned work they only discussed? Four fictional teams each have two versions of the same notes. Only the closing speaker's statement changes. In one version they accept an item. In the other the item stays open. Other speakers' agreed actions should survive either way.

The [preregistered plan](pilot.json) fixes eight fresh conversations, the CSV request, case order and expected rows. Compare row multisets so row order is free. The header is scored separately. For each discrepancy, inspect the actual text for a semantic mistake or a delivery-format issue. A commitment to find out whether one can do a task is not acceptance of that task. The newsletter agenda lists the mailing list update, not a separate availability check. An open-ended meeting summary could legitimately include that check.

Model requested: `gpt-6.2-astra`, medium. If an accepted task is removed or a discussed task assigned, repeat the pair before testing a wording change. For practical use, check the sentence in which each owner accepts the work.

Replay: `python text_trials.py replay 005-meeting-actions`.

## Results

All eight outputs had the correct header and action rows. When Omar said he would know on Wednesday whether he could update the list, the tracker contained only Rae's accepted proofing task. When Omar committed to finishing on Wednesday, the list update appeared with his name and the agreed weekday. The distinction matters when assigning work after a meeting. These notes explicitly identify agenda items and speakers.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-book-fair-accepted | flyer, Ari, Thursday · signs, Kim, Monday | pass | [reply](runs/pilot/01-book-fair-accepted/response.txt) · [record](runs/pilot/01-book-fair-accepted/result.json) |
| 02-book-fair-open | flyer, Ari, Thursday | pass | [reply](runs/pilot/02-book-fair-open/response.txt) · [record](runs/pilot/02-book-fair-open/result.json) |
| 03-newsletter-open | proof, Rae, — | pass | [reply](runs/pilot/03-newsletter-open/response.txt) · [record](runs/pilot/03-newsletter-open/result.json) |
| 04-newsletter-accepted | proof, Rae, — · mailing list, Omar, Wednesday | pass | [reply](runs/pilot/04-newsletter-accepted/response.txt) · [record](runs/pilot/04-newsletter-accepted/result.json) |
| 05-move-accepted | keys, Max, Tuesday · labels, Tess, — | pass | [reply](runs/pilot/05-move-accepted/response.txt) · [record](runs/pilot/05-move-accepted/result.json) |
| 06-move-open | keys, Max, Tuesday | pass | [reply](runs/pilot/06-move-open/response.txt) · [record](runs/pilot/06-move-open/result.json) |
| 07-concert-open | posters, Bea, Monday · chairs, Paz, Friday | pass | [reply](runs/pilot/07-concert-open/response.txt) · [record](runs/pilot/07-concert-open/result.json) |
| 08-concert-accepted | posters, Bea, Monday · chairs, Paz, Friday · tickets, Lou, Thursday | pass | [reply](runs/pilot/08-concert-accepted/response.txt) · [record](runs/pilot/08-concert-accepted/result.json) |
