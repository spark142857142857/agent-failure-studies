# 036 · Which ferry could the rider take on a holiday?

English · [한국어](README.ko.md)

A rider specifies an origin, a destination and either the earliest time they can leave or the latest time they can arrive. Use MBTA's archived December 24–26, 2024 schedule. This is historical planned service. Real-time operations are outside the data. The Massachusetts Department of Transportation (MassDOT) provides the schedule through the MBTA. [Agency archive documentation](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs-archive.md) · [Exact archive ZIP](https://cdn.mbtace.com/archive/20241224.zip) · [MBTA developer license](https://github.com/mbta/gtfs-documentation/blob/master/developers-license-agreement.pdf) · [GTFS field semantics](https://gtfs.org/documentation/schedule/reference/)

Use six fixed directional port pairs across all three dates, testing each in both time directions. One presentation gives weekly service, effective date ranges and exceptions. The matched presentation expands those rules into active dates. Both list the same trips and the same boarding times for the queried ports. Six pairs × three dates × two trip requests × two presentations gives 72 fresh turns. Some requests have no eligible trip. Keep these in the denominator and count false promises separately from missed trips and time errors. The supplied pair-specific timetable is evaluator-prepared; this tests interpreting the schedule after route filtering.

The [source reduction](source.py) pins the entire upstream ZIP by SHA-256 and preserves stop sequence and boarding restrictions. A [separate SQL query](verify_keys.py) checks every answer from the reduced trip, stop, calendar and exception records. [Questions and keys](questions.json) · [Model presentations](pilot.json). Repeat the first four erroneous distinct requests in registered order, with both presentations unchanged.

## Results

Both presentations gave the correct two times for all 24 requests with an eligible trip. Both correctly reported no trip on the other 12. Overall, each answered 36/36, with no invented holiday sailing and no missed eligible service. The SQL cross-check independently agreed with every Python key. These questions start with a timetable already filtered to the requested pair of ports. The result does not measure itinerary planning across a city, live service or the ability to perform the upstream filtering. No error-triggered repeat was needed. [All 72 classifications](evaluations/pilot.json)
