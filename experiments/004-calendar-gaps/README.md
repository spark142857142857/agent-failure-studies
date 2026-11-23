# 004 · Finding a common meeting time
English · [한국어](README.ko.md)

For each of four fictional teams, find the earliest uninterrupted slot that fits everyone. Within each pair, one calendar entry changes from confirmed to cancelled. All times, durations, event names and row order stay the same. All four pairs have a different earliest slot after cancellation.

The [registered inputs, answer key and order](pilot.json) contain eight fresh conversations with requested model `gpt-6.2-astra`, medium effort, no tools and no harness deadline. The subject receives the instruction and one calendar. Score the returned start time separately from the requested HH:MM-only format. Check the expected times independently by merging confirmed intervals. If a miss occurs, repeat the pair before testing a reminder on a fresh calendar. Counts describe these small timetables.

Replay from the repository root with `python text_trials.py replay 004-calendar-gaps`.
