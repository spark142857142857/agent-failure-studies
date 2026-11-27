-- Independent replay from observed vehicle rows, advertised trip updates and static stop records.
WITH distinct_reports AS (
    SELECT DISTINCT trip, vehicle, measured, sequence, stop, state
    FROM vehicles
    WHERE receipt - measured BETWEEN 0 AND 120
),
per_timestamp AS (
    SELECT trip, vehicle, measured, MIN(sequence) AS sequence, MIN(stop) AS stop,
           MIN(state) AS state, COUNT(*) AS versions
    FROM distinct_reports
    GROUP BY trip, vehicle, measured
),
with_next AS (
    SELECT *, LEAD(measured) OVER w AS upper_time, LEAD(sequence) OVER w AS next_sequence,
           LEAD(state) OVER w AS next_state, LEAD(versions) OVER w AS next_versions
    FROM per_timestamp
    WINDOW w AS (PARTITION BY trip, vehicle ORDER BY measured)
),
intervals AS (
    SELECT v.trip, v.sequence, v.measured AS lower_time, v.upper_time, v.next_sequence,
           s.station_name, s.train, s.seconds_since_midnight,
           ROW_NUMBER() OVER (PARTITION BY v.trip, v.sequence ORDER BY v.upper_time, v.measured, v.vehicle) AS occurrence
    FROM with_next AS v
    JOIN stop_map AS m ON m.stop = v.stop
    JOIN timetable AS s ON s.trip_id = substr(v.trip, instr(v.trip, '/') + 1)
        AND s.sequence = v.sequence AND s.station = m.station
    WHERE v.versions = 1 AND v.next_versions = 1 AND v.state = 'STOPPED_AT'
        AND v.next_state IN ('IN_TRANSIT_TO', 'INCOMING_AT', 'STOPPED_AT')
        AND v.next_sequence > v.sequence AND v.upper_time - v.measured <= 150
),
boards AS (
    SELECT b.trip, b.sequence, b.published, b.forecast
    FROM predictions AS b
    JOIN stop_map AS m ON m.stop = b.stop
    JOIN timetable AS s ON s.trip_id = substr(b.trip, instr(b.trip, '/') + 1)
        AND s.sequence = b.sequence AND s.route = b.route AND s.station = m.station
    WHERE abs(b.receipt - b.published) <= 90 AND b.trip_state = 'SCHEDULED'
        AND b.stop_state = 'SCHEDULED' AND b.forecast > 0
),
eligible AS (
    SELECT i.*, b.published, b.forecast,
           ROW_NUMBER() OVER (PARTITION BY i.trip, i.sequence
               ORDER BY abs(i.lower_time - b.published - 900), b.published) AS pref
    FROM intervals AS i
    LEFT JOIN boards AS b ON b.trip = i.trip AND b.sequence = i.sequence
        AND i.lower_time - b.published BETWEEN 600 AND 1200
    WHERE i.occurrence = 1
)
SELECT trip, sequence, station_name, train, lower_time, upper_time, next_sequence, published, forecast,
       CASE WHEN published IS NOT NULL THEN
           unixepoch(substr(trip,1,4) || '-' || substr(trip,5,2) || '-' || substr(trip,7,2) || 'T00:00:00-05:00')
           + seconds_since_midnight END AS scheduled
FROM eligible
WHERE pref = 1
ORDER BY trip, sequence;
