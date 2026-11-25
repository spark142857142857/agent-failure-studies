# 070 · Can I trust a monthly crossing report?

English · [한국어](README.ko.md)

A planner wants the west and east counts for weekdays and weekends at Seattle’s Fremont Bridge during the 08:00 hour. Each month supplied one row per eligible day and the day classification. One request asked for the finished CSV. The other asked for a query we ran in SQLite. Both received the same numbers. [City of Seattle source](https://data.seattle.gov/d/65db-xm6k) · [2019 input](../068-counter-charts/source/2019.csv) · [2018 input](source/2018.csv)

Across all 12 months in 2019, both routes delivered all four numeric subtotals for every month. The held-out 2018 results also matched for every month. All 24 submitted queries continued to work on the other 11 months in their year and on an input with changed counts. Those 288 executions reuse existing queries. The study observed 48 fresh answers. No numeric error triggered the registered repeat. [Pilot results](evaluations/pilot.json) · [Held-out results](evaluations/transfer.json)
