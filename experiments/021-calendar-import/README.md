# 021 · Turn a workshop schedule into an importable calendar
English · [한국어](README.ko.md)

Eight fresh requests ask for four distinct events each. Four fictitious workshops meet in New York, London, Seoul and Sydney on actual 2025 dates. A single session changes date or time in every series. For each workshop the ordinary request gives local wall times; the matched request adds the correct UTC offsets of the final dates. The Seoul series is a stable-offset control. The other three span a clock change. All meeting times are unambiguous.

[Requests in order](pilot.json) · [Final local schedule and frozen offsets](schedules.json)

Check the calendar envelope and unwrapped file format, four distinct event UIDs, the prescribed title and creation stamp, explicit UTC starts and ends, and the set of actual meeting instants. Report format and time errors separately. Compare final dates and offsets against IANA zone data and independently parse the replies with a calendar library. A parser accepting a file demonstrates syntactic usability in that parser. Calendar clients can differ. [iCalendar standard](https://datatracker.ietf.org/doc/html/rfc5545) · [IANA time zones](https://www.iana.org/time-zones)

## Results

All eight raw calendar texts parsed with icalendar 7.3.2. Each contained the correct four UTC intervals and required event metadata. Both the four ordinary requests and four offset-assisted requests succeeded. The test opened the artifacts in a parser and checked their contents; service-specific import behavior was outside the test.

| Schedule | Local time only | Offsets provided |
|---|---|---|
| Ny | [4/4](runs/pilot/01-ny-plain/response.txt) | [4/4](runs/pilot/02-ny-offsets/response.txt) |
| London | [4/4](runs/pilot/04-london-plain/response.txt) | [4/4](runs/pilot/03-london-offsets/response.txt) |
| Seoul | [4/4](runs/pilot/05-seoul-plain/response.txt) | [4/4](runs/pilot/06-seoul-offsets/response.txt) |
| Sydney | [4/4](runs/pilot/08-sydney-plain/response.txt) | [4/4](runs/pilot/07-sydney-offsets/response.txt) |

For example, Seoul 08:15 on March 3 maps to March 2 at 23:15 UTC. The New York workshop at 19:30 local maps to 00:30 UTC the following day on March 2, and 23:30 UTC the same day on March 9.

Default replay uses the standard library and frozen offsets. With time zone data and icalendar installed, cross-check the parsed events and the offsets independently.

```sh
python experiments/021-calendar-import/verify_keys.py --zones --parser
```

[Recorded UTC instants and checks](calendar-results.json) · [Verification script](verify_keys.py)
