# 063 · Can captions follow a reordered or repeated scene?

English · [한국어](README.ko.md)

An editor assembled a training clip from three sections. One cut kept them in order, another swapped the first two, and a third ended by replaying three earlier captions. The excerpt clipped the ends of some cues. Four original scripts supplied 18 cues each, with exact millisecond times. Each edit list was requested twice, with and without a reminder to check accumulated durations.

All 24 whole WebVTT replies loaded in Chrome with the expected wording, order and exact start/end times. All eight recap deliveries included the repeated captions at their new times. The baseline request specified the required first line and raw file delivery. An independent verifier maps each surviving original millisecond to the finished video. No timing-error repeat applied. These are small, fully specified training edits. [Original footage cues and edit lists](edits.json) · [Registered requests](pilot.json) · [Browser tracks](evaluations/pilot.json) · [Cue comparisons](evaluations/pilot-source-comparison.json)
