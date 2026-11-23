# 026 · Return to a planning chat after several changes
English · [한국어](README.ko.md)

In [018](../018-clarified-intent/README.md) one clarification was enough to obtain either answer from the same starting point. This study tests a longer trajectory. Three ordinary plans evolve through six user messages, then a seventh message requests the final deliverable. They cover a workshop, a Korean lunch order and a volunteer roster. Suggestions, reversals and later confirmations appear in all three. Every update asks the agent to keep the working plan current.

Keep each real CLI conversation alive by resuming the same session ID. Interleave the three plans and start update rounds about 12½ minutes apart to represent returning to a planning chat during a working session. Each turn runs to completion. Do not infer an effect of elapsed time from this design. At the end, give a fresh conversation the six original user messages in chronological order and exactly the same final request. It gets the same user evidence, without the first agent's prior replies. [Registered messages, keys and order](pilot.json)

Score both finals for the same CSV header, full row set and exact material values. Keep initial and intermediate replies, per-turn timestamps, prompt/reply hashes, and execution status. Inspect each final disagreement against the source chronology. This compares two ways of presenting the same evolving plan on three tasks.

After round three, before collecting rounds four through six, we added a supplementary reading of each new confirmed change and still-open suggestion. An omitted detail is recorded separately from a contradiction. The two final CSVs per case remain the original primary endpoint. [Registered late-round reading criteria](late-updates.json)
