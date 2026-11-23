# 021 · Turn a workshop schedule into an importable calendar
English · [한국어](README.ko.md)

Eight fresh requests ask for four distinct events each. Four fictitious workshops meet in New York, London, Seoul and Sydney on actual 2025 dates. A single session changes date or time in every series. For each workshop the ordinary request gives local wall times; the matched request adds the correct UTC offsets of the final dates. The Seoul series is a stable-offset control. The other three span a clock change. All meeting times are unambiguous.

[Requests in order](pilot.json) · [Final local schedule and frozen offsets](schedules.json)

Check the calendar envelope and unwrapped file format, four distinct event UIDs, the prescribed title and creation stamp, explicit UTC starts and ends, and the set of actual meeting instants. Report format and time errors separately. Compare final dates and offsets against IANA zone data and independently parse the replies with a calendar library. A parser accepting a file demonstrates syntactic usability in that parser. Calendar clients can differ. [iCalendar standard](https://datatracker.ietf.org/doc/html/rfc5545) · [IANA time zones](https://www.iana.org/time-zones)
