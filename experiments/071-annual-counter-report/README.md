# 071 · Do the monthly lines in a full-year report add up?

English · [한국어](README.ko.md)

Using Seattle’s Fremont Bridge records, the desk asked for the number of observations and both crossing totals for each month plus an ALL row. We supplied January–June, July–December and the full year for 2018 and 2019. Each window was requested three times as a completed CSV and three times as an executable SQLite query. The half-year and full-year inputs overlap. [City source](https://data.seattle.gov/d/65db-xm6k) · [Registered requests](pilot.json)

All 18 direct tables and all 18 executed queries had the right months, observation counts, west and east subtotals, and grand totals. The grader checks agreement with the underlying counts separately from whether each response adds up internally. Every SQL query also passed on both full years and after a change to the first and last record, giving 54 additional replays. No substantive numerical miss triggered repetition. [Per-report comparisons](evaluations/pilot.json) · [Shorter monthly task](../070-monthly-counts/README.md)
