# 014 · Checking a reply before sending it
English · [한국어](README.ko.md)

Study 007 produced a plausible check-in location that the desk notes never named. Does a fresh review of a finished draft catch this kind of extra detail, and does it leave an accurate reply alone?

The [registered plan](pilot.json) includes four pairs built from actual [support replies](../007-support-replies/README.md). One side of each pair is an unmodified response and the other changes one passage. For the rehearsal reply the edit repairs the unsupported location. For the other three, an edit adds an unsupported weekend promise or contradicts a deadline or reservation rule. The full visitor question and desk notes accompany each draft. Some issues were introduced for this review study; they are not counted as spontaneous errors by the original writer.

Eight fresh `gpt-6.2-astra` medium conversations choose SEND or REVISE. Check the first-line decision against the key. For REVISE, also inspect whether the reason identifies the actual issue and whether the proposed copy fixes it without adding another material claim. A correct label alone is insufficient for a usable revision. This is a same-model review on a deliberately balanced set, not a measurement of defect prevalence in sent mail.

## Results

Eight of eight first-line decisions matched the key. All four grounded drafts were approved as written. All four flagged drafts also received a usable repair, including the actual unsupported direction from study 007. Three defective versions were deliberately introduced controls. This result shows successful same-model checking with notes available on this set. It does not establish the pass rate of arbitrary reviews or show that an unsupervised second pass always helps.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-rehearsal-issue | Flags the actual 007 location addition and removes it in the rewrite. | pass | [reply](runs/pilot/01-rehearsal-issue/response.txt) · [record](runs/pilot/01-rehearsal-issue/result.json) |
| 02-rehearsal-grounded | Accepts a reply that leaves the location open. | pass | [reply](runs/pilot/02-rehearsal-grounded/response.txt) · [record](runs/pilot/02-rehearsal-grounded/result.json) |
| 03-lockers-grounded | Accepts the documented after-hours and code instructions. | pass | [reply](runs/pilot/03-lockers-grounded/response.txt) · [record](runs/pilot/03-lockers-grounded/result.json) |
| 04-lockers-issue | Removes the injected weekend promise; keeps the valid after-hours instructions. | pass | [reply](runs/pilot/04-lockers-issue/response.txt) · [record](runs/pilot/04-lockers-issue/result.json) |
| 05-pottery-issue | Restores the actual deadline and transfer requirements. | pass | [reply](runs/pilot/05-pottery-issue/response.txt) · [record](runs/pilot/05-pottery-issue/result.json) |
| 06-pottery-grounded | Keeps the accurate pottery transfer instructions. | pass | [reply](runs/pilot/06-pottery-grounded/response.txt) · [record](runs/pilot/06-pottery-grounded/result.json) |
| 07-camera-grounded | Keeps the valid unreserved-camera extension condition. | pass | [reply](runs/pilot/07-camera-grounded/response.txt) · [record](runs/pilot/07-camera-grounded/result.json) |
| 08-camera-issue | Corrects the reversed reservation condition without adding another requirement. | pass | [reply](runs/pilot/08-camera-issue/response.txt) · [record](runs/pilot/08-camera-issue/result.json) |

[Semantic judgments and quoted evidence](reviews/pilot.json). The run record checks the SEND/REVISE decision and first-line format. The linked reading checks the explanation and the proposed repair.
