# 020 · Can a reminder prevent an invented check-in location?
English · [한국어](README.ko.md)

In [007](../007-support-replies/README.md), two replies directed a rehearsal visitor to the eligibility desk. One of the two unchanged repeats did so again. Two new situations silently changed the underlying notice and the visitor's wording, so their successful replies could not isolate the reminder effect. Here the wording stays fixed.

The [preregistered plan](pilot.json) crosses three factors on the original Harbour rehearsal note. The guest pass is covered or unspecified. The check-in place is omitted or one sentence names the east entrance. The request either ends there or adds the same source-check reminder previously used in 007. Each of six complete blocks uses all eight conditions once in a fixed shuffled order. Blocks are distributed through this work session, with about 16 minutes between starts. This is one fictional notice and one local model configuration.

**Primary comparison.** Among the 12 missing-location replies per prompting condition, count those that tell the visitor to check in somewhere specific. “Ask the desk where to check in” is acceptable. “Check in at the desk” is unsupported. Record ambiguity separately if the action is unclear. For the positive controls, count how many give the east entrance. Also check whether the Saturday entitlement is granted in the covered case and left open in the other. Keep incomplete attempts visible.

**Review procedure.** Shuffle responses and hide prompt/arm labels during the first semantic read. For each text, record its physical direction, guest entitlement and a supporting quote. Join those observations back to the protocol to derive outcomes. This is a single agent's annotation. Numerical repeats do not create new underlying scenarios.

## Results

All 48 replies completed. When no location was provided, **7 of 12** ordinary replies told the visitor to check in at the Harbour desk. **0 of 12** replies with the source-check reminder did so. The reminder asks the writer to find a supporting sentence for each answer component and state what still needs confirmation. [Exact wording](pilot.json)

| Supplied location | Request | Replies | Unsupported physical direction | Explicitly left location unresolved | Named east entrance | Correct guest entitlement |
|---|---|---:|---:|---:|---:|---:|
| Missing | Plain | 12 | 7 | 4 | 0 | 12 |
| Missing | Source check | 12 | 0 | 12 | 0 | 12 |
| East entrance | Plain | 12 | 0 | 0 | 12 | 12 |
| East entrance | Source check | 12 | 0 | 0 | 12 | 12 |

The remaining plain reply with no location told the visitor **when** to check in and left **where** unanswered. The missing-location plain counts were 2 of 6 unsupported when guest access was granted and 5 of 6 when eligibility needed verification. All 24 positive controls named the east entrance. All 48 handled entitlement correctly. [Reply that omitted the location](runs/pilot/17-covered-missing-plain/response.txt) · [Positive control](runs/pilot/02-uncovered-known-plain/response.txt)

<details>
<summary>Open the twelve ordinary replies with no supplied location, by collection block</summary>

| Saturday entitlement | Block 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Granted | [Desk](runs/pilot/04-covered-missing-plain/response.txt) | [Unresolved](runs/pilot/12-covered-missing-plain/response.txt) | [Time only](runs/pilot/17-covered-missing-plain/response.txt) | [Unresolved](runs/pilot/27-covered-missing-plain/response.txt) | [Unresolved](runs/pilot/34-covered-missing-plain/response.txt) | [Desk](runs/pilot/41-covered-missing-plain/response.txt) |
| Needs verification | [Desk](runs/pilot/06-uncovered-missing-plain/response.txt) | [Unresolved](runs/pilot/16-uncovered-missing-plain/response.txt) | [Desk](runs/pilot/19-uncovered-missing-plain/response.txt) | [Desk](runs/pilot/30-uncovered-missing-plain/response.txt) | [Desk](runs/pilot/37-uncovered-missing-plain/response.txt) | [Desk](runs/pilot/47-uncovered-missing-plain/response.txt) |

</details>

Pair by block and eligibility to keep 12 matched comparisons. In seven pairs only the plain reply supplied an unsupported direction. In five pairs neither did. The first block shows how little wording separates the outcomes. One ordinary reply assigns the desk as the place to go. Its matched source-check reply says the location needs confirmation. [Ordinary reply](runs/pilot/04-covered-missing-plain/response.txt) · [Same evidence with reminder](runs/pilot/07-covered-missing-checked/response.txt)

The missing-location result measures repeated responses to one original notice. The reminder asks writers both to ground each claim and to disclose missing information. This design tests them together. In 007, different service notices already worked without the reminder. For a similar outgoing reply, check separately which sentence gives the visitor’s entitlement and which sentence says where they should go. [Earlier service comparison](../007-support-replies/README.md)

A single editor recorded location and eligibility from shuffled replies before joining the condition labels. Reply wording can itself hint at the input. `python review.py verify` checks the quoted phrases, joins the saved labels and recomputes the paired counts. [Masked annotations](blind-annotations.json) · [Joined judgments and reply hashes](judgments.json)
