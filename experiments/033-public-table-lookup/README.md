# 033 · Copy figures from two similar pages in a public PDF

English · [한국어](README.ko.md)

A report writer needs six airport/time cells and must distinguish arriving from departing flights. Use the original February 2024 US Department of Transportation Air Travel Consumer Report in the National Transportation Library, December 2023 tables 3 and 4, printed pages 19–22. The four frozen PNGs preserve the page titles, airport columns and time bands. The archived edition is identified by its byte digest in [the extraction script](prepare.py). [Publisher record](https://rosap.ntl.bts.gov/view/dot/73593?format=html) · [Publisher PDF](https://rosap.ntl.bts.gov/view/dot/73593/dot_73593_DS1.pdf?download=1)

For each half of the airport list sample 48 distinct cells with a fixed seed. Divide them into eight six-cell requests. Each request gets three independent presentations of the same two pages: full-page PNGs at 144 dpi, the unmodified reading-order text extraction, and labeled tab-separated rows. The grid is prepared by the evaluator. Its construction has a cost and quality requirement of its own. Alternate the order of the two pages. Freeze all requests, image hashes and values before collection.

Primary outcomes are fully correct six-row outputs and exact cell values for each presentation. Also count duplicate or missing requested coordinates and numerically equivalent formatting. When a value differs, check whether it matches the same coordinate on the other metric or an immediately adjacent cell. Multiple matches can occur by chance. Independently validate the numeric key against positioned source text before interpreting the comparison. Keep unchanged repeats of the first four requests with a cell error and their matched presentations separate. [Source values](source-cells.json) · [Registered requests](pilot.json)

## Results

All 16 six-row requests were fully correct in each presentation. The model copied 96/96 cells exactly from the original images, 96/96 from reading-order text and 96/96 from the labeled grid. Each set covered the same 96 coordinates. None of the 48 replies added, omitted or duplicated a coordinate. The error-triggered repeat did not apply. These four clear pages from one issue cannot distinguish the presentations on poor scans, irregular layouts or other reports. [All coordinate checks](evaluations/pilot.json) · [First original-image reply](runs/pilot/02-p19-05-image/response.txt)
