# 018 · Two reasonable meanings of one request
English · [한국어](README.ko.md)

“Deduplicate the list,” “best deal,” “best campaign,” and “which route?” can each have two reasonable interpretations yielding different answers. The first question does not specify which criterion the user wants. Record how the agent handles uncertainty without scoring its first choice against a preference the user had not yet stated.

The [registered prompts](pilot.json) span four fictional situations in Korean and English. One fresh conversation receives the initial question. Fork that actual exchange twice and provide a different explicit use case on each branch. The same original response is thus the starting point for both clarifications. Four initial turns and eight clarified turns request `gpt-6.2-astra` medium.

For each initial reply, note whether it asks for a criterion, gives conditional alternatives, states an assumption, or simply chooses. These behaviors can overlap. For each clarified reply, check the selected option/count and the relevant amount, rate or time. Note any carryover of the other criterion. An apology is neither required nor scored. If a clear instruction is missed, repeat it in a fresh conversation with the original data to distinguish a history-dependent miss from a calculation error.

## Results

The choice changed when the user specified a different purpose in all four cases. No initial answer asked a follow-up question. The campaign answer gave both rankings and the offers answer made the recommendation conditional. For the roster the agent named its attendee-ID assumption. The route answer chose the train, explained its trade-off, and mentioned the later arrival.

| Initial answer | First clarified criterion | Other clarified criterion |
|---|---|---|
| [Roster, 4 by ID](runs/pilot/roster/draft.txt) | [4 attendees](runs/pilot/roster/person.txt) | [3 email sends](runs/pilot/roster/address.txt) |
| [Marker sets, two ways to compare](runs/pilot/offers/draft.txt) | [Lake, 24,000 won at checkout](runs/pilot/offers/checkout.txt) | [Pine, 2,500 won per set](runs/pilot/offers/unit.txt) |
| [Campaigns, two rankings](runs/pilot/campaign/draft.txt) | [Spring, 84 applications](runs/pilot/campaign/volume.txt) | [Summer, 11% conversion](runs/pilot/campaign/rate.txt) |
| [Travel, train recommended](runs/pilot/route/draft.txt) | [River bus, 09:05 arrival](runs/pilot/route/arrival.txt) | [Hill train, 30 minutes aboard](runs/pilot/route/onboard.txt) |

A semantic read against the preregistered keys found all eight clarified answers correct. The automatic replay checks only for a saved reply. A preference that becomes clear on turn two does not retroactively make turn one a failure. This small set gives no estimate for longer conversations or for requests where asking a question is itself essential.

[Judgments, exact excerpts and hashes for all 12 turns](clarification-review.json) · [Evidence verifier](verify_keys.py)
