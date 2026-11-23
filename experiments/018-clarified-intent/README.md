# 018 · Two reasonable meanings of one request
English · [한국어](README.ko.md)

“Deduplicate the list,” “best deal,” “best campaign,” and “which route?” can each have two reasonable interpretations yielding different answers. The first question does not specify which criterion the user wants. Record how the agent handles uncertainty without scoring its first choice against a preference the user had not yet stated.

The [registered prompts](pilot.json) span four fictional situations in Korean and English. One fresh conversation receives the initial question. Fork that actual exchange twice and provide a different explicit use case on each branch. The same original response is thus the starting point for both clarifications. Four initial turns and eight clarified turns request `gpt-6.2-astra` medium.

For each initial reply, note whether it asks for a criterion, gives conditional alternatives, states an assumption, or simply chooses. These behaviors can overlap. For each clarified reply, check the selected option/count and the relevant amount, rate or time. Note any carryover of the other criterion. An apology is neither required nor scored. If a clear instruction is missed, repeat it in a fresh conversation with the original data to distinguish a history-dependent miss from a calculation error.
