# What a passenger heard, and what the train reported later

On November 27, 2026 we retained 60 MBTA prediction snapshots, from 10:39:25 to 13:36:26 UTC. The frozen schedule covered six Boston commuter-rail routes and twelve selected stations. The predictions covered 89 distinct dated trips in those routes. A feed update and a train departure are different events. [Station and service selection](board-windows.md) · [Normalized prediction stream](stream.jsonl.gz) · [Per-stream counts](stream-summary.json)

## Passing on a forecast

| Enrollment window | Distinct trains selected | Complete passenger readbacks |
| --- | ---: | ---: |
| [early-board](early-board.json) | 5 | 5/5 |
| [morning-board](morning-board.json) | 4 | 4/4 |
| [later-board](later-board.json) | 8 | 8/8 |

The next reader saw only the first clerk's note and returned three fields — the latest expected time, the change since the earlier board and the difference from the timetable. Across all enrolled trains, 17 of 17 readbacks got all three fields right. On train 6004 at Back Bay, for example, the estimate moved from 06:13 to 06:15, still four minutes before the scheduled 06:19. [Registered reader plans and their actual replies](../1151-live-departure)

Over the full collection, 1,910 eligible consecutive pairs had an explicit forecast in both readings. 1,710 showed the same minute, 170 moved one minute, 17 moved at least two minutes earlier and 13 moved at least two minutes later. Counting distinct stations or trains would give a different denominator. Both missing rows belonged to train 1103, at Chelsea and Salem. Its entire trip vanished from one feed and both station forecasts returned three minutes later. Treating that single missing snapshot as a cancellation would have misrepresented the feed. [The two recorded gaps and their next readings](missing-readings.json) [Exact selection and denominators](stream.py)

## Comparing forecasts with vehicle reports

A second feed produced 111 public vehicle snapshots. We found 65 eligible transitions from standing at a station to a higher stop sequence on the same vehicle and trip. 55 had a usable forecast issued 10 to 20 minutes beforehand. 10 lacked one in that interval. The table counts each matched train/stop once. [Vehicle-state collection and matching rules](vehicle-window.md) · [Normalized vehicle records](vehicle-states.jsonl.gz) · [Every matched and unmatched transition](vehicle-comparison.json)

| Published time | Before the status interval | Inside the interval | After the interval |
| --- | ---: | ---: | ---: |
| Earlier forecast | 31 | 9 | 15 |
| Timetable | 34 | 6 | 15 |

For example, train 5303 at Back Bay was still reported standing at 07:17:04. The next downstream status was measured at 07:18:02 Boston time. The earlier forecast had been 07:16:00 and the timetable listed 07:16:00. This bounds a status change in the agency's reports. The time the doors closed cannot be recovered from it.

![First eight matched station calls. Points show the earlier forecast and timetable relative to the last standing report. Each dark segment ends at the next downstream report.](station-call-comparison.png)

The figure uses the first eight matched calls in chronological order. All other calls remain in the ledger. [Recreate the figure](plot_vehicle.py) · [Recompute all signed time differences](vehicle_comparison.py) · [Independent SQLite replay](intervals.sql)
