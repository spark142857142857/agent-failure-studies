# 008 · Summarising a month of rainfall
English · [한국어](README.ko.md)

Can a monthly summary be copied into a report when a spreadsheet arrives oldest-first or newest-first? Use four consecutive months fixed before any model call. Each pair has the same observations in reverse order. Every run receives one full month with dates and precipitation amounts, and requests the observation count, wet-day count (at least 1.0 mm), total and peak. Amounts under the threshold still contribute to total rainfall. The model works directly from the supplied table without a calculator or other tools.

The [source CSV](source.csv) is a frozen NOAA NCEI GHCN-Daily metric projection for station USW00094728, June–September 2024, retrieved on 2026-11-23. Use the archived copy to reproduce these results, as historical observations may be revised. [NOAA data request](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2024-06-01&endDate=2024-09-30&dataTypes=PRCP&units=metric&format=csv) · [GHCN-Daily dataset](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) · [NCEI service documentation](https://www.ncei.noaa.gov/access/search/documentation/data-service/)

The [plan builder](build_plan.py) uses exact decimal arithmetic. Its [registered output](pilot.json) fixes the inputs, answers and order. Count numeric content errors separately from CSV formatting after inspecting discrepancies. A practical check is to calculate the threshold count separately from the sum of the entire column. If an arithmetic error occurs, repeat both orders for that month before testing an intervention. Results concern direct answers from `gpt-6.2-astra` medium. A tool-assisted workflow can be studied separately.

Replay with `python text_trials.py replay 008-monthly-rain`.
