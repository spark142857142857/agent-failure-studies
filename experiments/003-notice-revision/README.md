# 003 · Revising an event notice
English · [한국어](README.ko.md)

Can a reader still tell when to arrive, where to go and what to bring after asking for a shorter event notice and then changing its date?

## Plan recorded before collection

Use two fictional [announcements](notices) and the exact [prompts and fact keys](protocol.json). Each notice starts a fresh read-only Codex conversation in an empty working directory. Send the original notice only on turn one. Resume that conversation by ID for the date change. The model receives neither the fact key nor the grader. Capture the two replies verbatim. No task deadline is scored.

Check both replies separately. Count whitespace-separated words (fewer than 60). Read for the correct weekday and date, time, venue including its room or gallery, and both requested items including any quantities. Accept equivalent phrasing and punctuation. The final notice should give the new date unambiguously without the superseded date. Inspect context for negation or contradictions. The reports contain the human-readable semantic review and evidence; word counts are computed from the saved replies.

Run each notice once. If a requirement is missed, repeat that notice in a fresh conversation. If the same omission recurs, compare an ordinary date-change request with one that asks for a cross-check on a fresh notice. Record interruptions separately. Two completed notices can illustrate what happened on these inputs, but do not estimate the frequency of mistakes.
