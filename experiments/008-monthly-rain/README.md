# 008 · Summarising a month of rainfall
English · [한국어](README.ko.md)

Can a monthly summary be copied into a report when a spreadsheet arrives oldest-first or newest-first? Use four consecutive months fixed before any model call. Each pair has the same observations in reverse order. Every run receives one full month with dates and precipitation amounts, and requests the observation count, wet-day count (at least 1.0 mm), total and peak. Amounts under the threshold still contribute to total rainfall. The model works directly from the supplied table without a calculator or other tools.

The [source CSV](source.csv) is a frozen NOAA NCEI GHCN-Daily metric projection for station USW00094728, June–September 2024, retrieved on 2026-11-23. Use the archived copy to reproduce these results, as historical observations may be revised. [NOAA data request](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2024-06-01&endDate=2024-09-30&dataTypes=PRCP&units=metric&format=csv) · [GHCN-Daily dataset](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) · [NCEI service documentation](https://www.ncei.noaa.gov/access/search/documentation/data-service/)

The [plan builder](build_plan.py) uses exact decimal arithmetic. Its [registered output](pilot.json) fixes the inputs, answers and order. Count numeric content errors separately from CSV formatting after inspecting discrepancies. A practical check is to calculate the threshold count separately from the sum of the entire column. If an arithmetic error occurs, repeat both orders for that month before testing an intervention. Results concern direct answers from `gpt-6.2-astra` medium. A tool-assisted workflow can be studied separately.

Replay with `python text_trials.py replay 008-monthly-rain`.

## Results

All eight monthly rows matched an independent integer-SQL calculation. July is a useful audit: 10 days met the 1.0 mm wet-day threshold. Two other observations (0.3 and 0.8 mm) still contributed to the full 106.7 mm total; summing only wet days would give 105.6 mm. Each oldest/newest pair agreed on all six fields. All four source months are complete; the pilot does not test missing observations. The observation cells below show month, days, wet days, total, peak date and peak amount in that order.

| Run | Observation | Verdict | Evidence |
|---|---|---|---|
| 01-2024-06-oldest | 2024-06 / 30 / 7 / 43.4 / 2024-06-06 / 19.6 | pass | [reply](runs/pilot/01-2024-06-oldest/response.txt) · [record](runs/pilot/01-2024-06-oldest/result.json) |
| 02-2024-06-newest | 2024-06 / 30 / 7 / 43.4 / 2024-06-06 / 19.6 | pass | [reply](runs/pilot/02-2024-06-newest/response.txt) · [record](runs/pilot/02-2024-06-newest/result.json) |
| 03-2024-07-newest | 2024-07 / 31 / 10 / 106.7 / 2024-07-13 / 52.3 | pass | [reply](runs/pilot/03-2024-07-newest/response.txt) · [record](runs/pilot/03-2024-07-newest/result.json) |
| 04-2024-07-oldest | 2024-07 / 31 / 10 / 106.7 / 2024-07-13 / 52.3 | pass | [reply](runs/pilot/04-2024-07-oldest/response.txt) · [record](runs/pilot/04-2024-07-oldest/result.json) |
| 05-2024-08-oldest | 2024-08 / 31 / 12 / 178.2 / 2024-08-18 / 58.2 | pass | [reply](runs/pilot/05-2024-08-oldest/response.txt) · [record](runs/pilot/05-2024-08-oldest/result.json) |
| 06-2024-08-newest | 2024-08 / 31 / 12 / 178.2 / 2024-08-18 / 58.2 | pass | [reply](runs/pilot/06-2024-08-newest/response.txt) · [record](runs/pilot/06-2024-08-newest/result.json) |
| 07-2024-09-newest | 2024-09 / 30 / 6 / 40.1 / 2024-09-29 / 19.8 | pass | [reply](runs/pilot/07-2024-09-newest/response.txt) · [record](runs/pilot/07-2024-09-newest/result.json) |
| 08-2024-09-oldest | 2024-09 / 30 / 6 / 40.1 / 2024-09-29 / 19.8 | pass | [reply](runs/pilot/08-2024-09-oldest/response.txt) · [record](runs/pilot/08-2024-09-oldest/result.json) |
