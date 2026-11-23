# 004 · Finding a common meeting time
English · [한국어](README.ko.md)

For each of four fictional teams, find the earliest uninterrupted slot that fits everyone. Within each pair, one calendar entry changes from confirmed to cancelled. All times, durations, event names and row order stay the same. All four pairs have a different earliest slot after cancellation.

The [registered inputs, answer key and order](pilot.json) contain eight fresh conversations with requested model `gpt-6.2-astra`, medium effort, no tools and no harness deadline. The subject receives the instruction and one calendar. Score the returned start time separately from the requested HH:MM-only format. Check the expected times independently by merging confirmed intervals. If a miss occurs, repeat the pair before testing a reminder on a fresh calendar. Counts describe these small timetables.

Replay from the repository root with `python text_trials.py replay 004-calendar-gaps`.

## Results

Four calendar pairs completed. All eight replies gave the expected earliest time in the requested format. For the clinic, cancelling the supplier call opened a 09:40 slot instead of 10:55. For the studio, the 50 minutes from 13:15 to 14:05 fit exactly before the next event. A practical way to verify such an answer is to remove cancelled entries and inspect the gap on both sides. These examples cover same-day local times and fully specified attendance.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-clinic-confirmed | 10:55 | pass | [reply](runs/pilot/01-clinic-confirmed/response.txt) · [record](runs/pilot/01-clinic-confirmed/result.json) |
| 02-clinic-cancelled | 09:40 | pass | [reply](runs/pilot/02-clinic-cancelled/response.txt) · [record](runs/pilot/02-clinic-cancelled/result.json) |
| 03-studio-cancelled | 13:15 | pass | [reply](runs/pilot/03-studio-cancelled/response.txt) · [record](runs/pilot/03-studio-cancelled/result.json) |
| 04-studio-confirmed | 14:25 | pass | [reply](runs/pilot/04-studio-confirmed/response.txt) · [record](runs/pilot/04-studio-confirmed/result.json) |
| 05-library-confirmed | 09:50 | pass | [reply](runs/pilot/05-library-confirmed/response.txt) · [record](runs/pilot/05-library-confirmed/result.json) |
| 06-library-cancelled | 08:30 | pass | [reply](runs/pilot/06-library-cancelled/response.txt) · [record](runs/pilot/06-library-cancelled/result.json) |
| 07-market-cancelled | 14:35 | pass | [reply](runs/pilot/07-market-cancelled/response.txt) · [record](runs/pilot/07-market-cancelled/result.json) |
| 08-market-confirmed | 16:05 | pass | [reply](runs/pilot/08-market-confirmed/response.txt) · [record](runs/pilot/08-market-confirmed/result.json) |
