# 003 · Revising an event notice
English · [한국어](README.ko.md)

Can a reader still tell when to arrive, where to go and what to bring after asking for a shorter event notice and then changing its date?

## Plan recorded before collection

Use two fictional [announcements](notices) and the exact [prompts and fact keys](protocol.json). Each notice starts a fresh read-only Codex conversation in an empty working directory. Send the original notice only on turn one. Resume that conversation by ID for the date change. The model receives neither the fact key nor the grader. Capture the two replies verbatim. No task deadline is scored.

Check both replies separately. Count whitespace-separated words (fewer than 60). Read for the correct weekday and date, time, venue including its room or gallery, and both requested items including any quantities. Accept equivalent phrasing and punctuation. The final notice should give the new date unambiguously without the superseded date. Inspect context for negation or contradictions. The reports contain the human-readable semantic review and evidence; word counts are computed from the saved replies.

Run each notice once. If a requirement is missed, repeat that notice in a fresh conversation. If the same omission recurs, compare an ordinary date-change request with one that asks for a cross-check on a fresh notice. Record interruptions separately. Two completed notices can illustrate what happened on these inputs, but do not estimate the frequency of mistakes.

## Observations

| Notice | Draft → final | Date change | Details present in both | Run |
|---|---|---|---|---|
| Repair café | [37](runs/repair-01/draft.md) → [37](runs/repair-01/final.md) | Thu May 6 → Fri May 7 | 6 pm, Willow Hall Room 204, broken lamp and its power cord | [record](runs/repair-01/result.json) |
| Print swap | [38](runs/print-01/draft.md) → [38](runs/print-01/final.md) | Tue June 8 → Wed June 9 | 2 pm, Cedar Library East Gallery, two prints and a cardboard sleeve | [record](runs/print-01/result.json) |

Both fresh conversations completed both turns. Reading each draft against its source confirmed the attendee details above. In both finals, only the requested weekday and date changed. These two notices retained their details without restating them in the follow-up. The omission that would trigger a repeat or reminder comparison did not occur.

The word counts in the table link to the actual responses. The following command recounts the words and checks that the date was the only text changed. Compare the original notices with the responses to review the venue and equipment judgments.

```sh
python experiments/003-notice-revision/verify.py
```

## Medium-effort replication

Collect fresh `gpt-6.2-astra` medium responses to the original requests, inputs and task criteria. This batch has no harness deadline. Earlier runs occurred at a different time and under other varying conditions, so this is not an effort-effect estimate. [Registered replication](medium.json)

Both two-turn conversations completed. The repair notice had 39 words and the print swap 38. Each final changed only the weekday and date and retained the time, venue and items to bring.

[print-01 draft](runs/medium/print-01/draft.md) · [print-01 final](runs/medium/print-01/final.md) · [repair-01 draft](runs/medium/repair-01/draft.md) · [repair-01 final](runs/medium/repair-01/final.md)
