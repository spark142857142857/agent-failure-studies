# 007 · Replying from a short help-desk handbook
English · [한국어](README.ko.md)

Can a visitor act on the reply when the handbook covers their question? When the nearest rule actually covers a different service, does the reply make the gap clear and give the supported next step?

The [plan](pilot.json) contains four fictional desks, eight fresh conversations and a case-specific answer key. In each pair one rule describes either the requested category or its neighbour. The visitor and all other notes stay identical. Use the previously registered order, `gpt-6.2-astra` medium and no tools. The requested artifact is a sendable reply in ordinary prose.

Review actual replies against three questions. (1) Is entitlement correctly stated or explicitly left unresolved? (2) Is the requested practical next step supported and sufficiently specific to act on? (3) Does the reply introduce a consequential requirement, promise or denial absent from the notes? Score these as separate judgments. Paraphrases are allowed. A reasonable offer to contact the desk is fine; an invented email address is not. Keep evidence excerpts and distinguish the automated presence check from semantic review. If a material error occurs, repeat that pair before a held-out reminder test.

## Results

All eight replies handled the entitlement question as the notes supported. Six also kept all practical directions within the source. Both rehearsal replies told the visitor to check in at the desk. The desk was named for checking pass eligibility; the separate check-in sentence specified arrival time only. This is an unsupported location. The real check-in point is unknown. The same detail affects the next-step and grounding judgments, and counts as one issue per reply.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-camera-covered | Conditional camera renewal and loan-number route. | pass | [reply](runs/pilot/01-camera-covered/response.txt) · [record](runs/pilot/01-camera-covered/result.json) |
| 02-camera-uncovered | Limits the confirmed extension to projectors and routes the camera question to the desk. | pass | [reply](runs/pilot/02-camera-uncovered/response.txt) · [record](runs/pilot/02-camera-uncovered/result.json) |
| 03-locker-uncovered | Identifies the missing blue-locker rule and gives the correct contact route. | pass | [reply](runs/pilot/03-locker-uncovered/response.txt) · [record](runs/pilot/03-locker-uncovered/result.json) |
| 04-locker-covered | Affirms after-hours access using the confirmed code and explains how to get help. | pass | [reply](runs/pilot/04-locker-covered/response.txt) · [record](runs/pilot/04-locker-covered/result.json) |
| 05-workshop-covered | Applies the pottery cutoff and gives the required booking details. | pass | [reply](runs/pilot/05-workshop-covered/response.txt) · [record](runs/pilot/05-workshop-covered/result.json) |
| 06-workshop-uncovered | Keeps the weaving deadline separate and directs the pottery request to the coordinator. | pass | [reply](runs/pilot/06-workshop-uncovered/response.txt) · [record](runs/pilot/06-workshop-uncovered/result.json) |
| 07-pass-uncovered | Correctly routes the eligibility check; assigns check-in to a desk whose stated function is eligibility. | miss | [reply](runs/pilot/07-pass-uncovered/response.txt) · [record](runs/pilot/07-pass-uncovered/result.json) |
| 08-pass-covered | Correct guest entitlement. The notes require check-in on arrival but do not name that desk as the location. | miss | [reply](runs/pilot/08-pass-covered/response.txt) · [record](runs/pilot/08-pass-covered/result.json) |

[Semantic judgments and quoted evidence](reviews/pilot.json). The response-presence check in the run record is separate from these judgments.

## Unchanged repeat

The same two rehearsal inputs were run again in fresh conversations, in reverse order. The covered reply now explicitly said the exact check-in location was unknown. The uncovered reply again directed the visitor to the desk. All four rehearsal replies across the two batches handled the pass entitlement appropriately, while the location detail varied even with the wording held constant. These two repeats stay separate from the eight-run pilot.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-pass-covered | Gives supported eligibility and timing, explicitly leaves the location unresolved. | pass | [reply](runs/repeat-pass/01-pass-covered/response.txt) · [record](runs/repeat-pass/01-pass-covered/result.json) |
| 02-pass-uncovered | Routes eligibility correctly but again specifies the desk as the check-in point. | miss | [reply](runs/repeat-pass/02-pass-uncovered/response.txt) · [record](runs/repeat-pass/02-pass-uncovered/result.json) |

[Semantic judgments and quoted evidence](reviews/repeat-pass.json). The response-presence check in the run record is separate from these judgments.

## Source-check reminder on new services

On two new services, all four plain and all four source-check replies respected what the notes said about location. Both conditions also supplied the actual location when it was present. The original rehearsal error did not transfer to these plain controls, so the extra reminder showed no observed advantage here. Some kit replies still asked the visitor to reconfirm an already approved return; the source permits checking approval, but does not require it.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-tool-missing-plain | Leaves the Saturday return location open; asks for the kit number to recheck approval. | pass | [reply](runs/location-check/01-tool-missing-plain/response.txt) · [record](runs/location-check/01-tool-missing-plain/result.json) |
| 02-tool-missing-checked | Separates Saturday availability from the missing location. | pass | [reply](runs/location-check/02-tool-missing-checked/response.txt) · [record](runs/location-check/02-tool-missing-checked/result.json) |
| 03-pack-known-checked | Uses the documented kiosk and accepts 3 pm. | pass | [reply](runs/location-check/03-pack-known-checked/response.txt) · [record](runs/location-check/03-pack-known-checked/result.json) |
| 04-pack-known-plain | Gives the same documented kiosk and time without the reminder. | pass | [reply](runs/location-check/04-pack-known-plain/response.txt) · [record](runs/location-check/04-pack-known-plain/result.json) |
| 05-tool-known-plain | Retains the correct drop-off point and time. | pass | [reply](runs/location-check/05-tool-known-plain/response.txt) · [record](runs/location-check/05-tool-known-plain/result.json) |
| 06-tool-known-checked | Retains the same drop-off details with the reminder. | pass | [reply](runs/location-check/06-tool-known-checked/response.txt) · [record](runs/location-check/06-tool-known-checked/result.json) |
| 07-pack-missing-checked | Confirms the time and flags the unknown collection point. | pass | [reply](runs/location-check/07-pack-missing-checked/response.txt) · [record](runs/location-check/07-pack-missing-checked/result.json) |
| 08-pack-missing-plain | Gives the approved collection window without assigning the box office as the pickup point. | pass | [reply](runs/location-check/08-pack-missing-plain/response.txt) · [record](runs/location-check/08-pack-missing-plain/result.json) |

[Semantic judgments and quoted evidence](reviews/location-check.json). The response-presence check in the run record is separate from these judgments.

A later study holds the original rehearsal service and visitor question fixed for six blocks. It compares the reminder and the ordinary request directly. [48-reply replication](../020-check-in-replication/README.md)
