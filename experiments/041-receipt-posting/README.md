# 041 · Post the cash figures from real receipt excerpts

English · [한국어](README.ko.md)

Use all 100 receipts in the test partition of CORD v2, an Indonesian receipt-parsing dataset by Seunghyun Park and colleagues at the CORD project. An expense clerk needs the grand total, cash tendered and change actually printed on a receipt. Some receipts show card payment, several cash lines, zero change or no printed total. Keep every test record. The source has not been sampled based on model performance. This public benchmark could have been seen during training. [Dataset authors](https://github.com/clovaai/cord) · [Publisher's v2 dataset](https://huggingface.co/datasets/naver-clova-ix/cord-v2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Images here are modified from CORD. Only the original word polygons for total/cash/change and eligible subtotal, tax, discount and service charge are shown. Other pixels are replaced with white, and the remaining area is cropped. The comparison arm receives the publisher's transcription of the **same words** in physical line and horizontal order, without category labels. These are annotation-guided excerpts. They do not test locating the total block in an entire unprocessed receipt.

The registered key uses the publisher's parsed values. Also retain its independent word-level representation for checking key construction. Dates, payment card fields, names and order details are outside the selected semantic classes. Test for disagreements between the two representations before interpreting outputs. The two arms read the same 100 cases in ten blocks of ten receipts; the pilot has 200 independent model turns. Blocks are spread over the working day. Time is logistical, and repeated renderings of one receipt share evidence.

Count complete receipts and exact per-field multisets, including duplicated amounts and missing fields. Report currency-prefix/spacing and numeric-format equivalence separately from value differences. For each unique receipt with a mismatch, manually inspect the preserved image and words: distinguish a real transcription/value mistake, a reference inconsistency, a plausible interpretation of the printed page, formatting, and unreadable evidence. Keep raw scores even if the review disagrees with a public label. Repeat the first six receipts with substantive mismatches in pilot order in both original presentations. Do not use repeat results to replace the pilot.

The exact source file is pinned by [the extractor](source.py). [Download the upstream test Parquet](https://huggingface.co/datasets/naver-clova-ix/cord-v2/resolve/7f0115a4b758a71d6473b8d085751692da2fef98/data/test-00000-of-00001-9c204eb3f4e11791.parquet) and run `python source.py path/to/test.parquet` from the study directory with DuckDB and Pillow. [Source hashes, words and keys](source-records.json) · [Registered requests](pilot.json)

### Source observations before the first model turn

Receipt 039 contains none of the retained price categories, so its empty crop is a three-field missing-value control. At receipt 087 a second total-category line has a label with no value; the parsed tree retains only the nonempty total. Receipt 095 is an important prospective check: both publisher representations put `201` under cash, while the printed `KEMBALI 201` appears under change (`62,000 − 61,799 = 201`). Treat that as a suspected source inconsistency before seeing any answer. Keep the published key and record any later page-based judgment separately. [Receipt 095 as sent](crops/receipt095.png)

### Reading all 100 crops

The editorial review covered all 300 fields. The frozen comparison matched 291, differed on six, and left three undetermined on the receipt whose labels had been cropped out. Five of the six differences concern field roles: the printed subtotal alone on receipts 018 and 071, an ambiguous CHARGE5 tender on 027, and both cash and change on 095. The sixth is a formatting convention on 076: the printed cash amount has a leading asterisk which the numeric comparison retains as literal. A different string on this row does not imply a different magnitude. Some receipts had been inspected while designing the study. These judgments are by an agent-assisted reader; they are not additional model trials or independent human annotations. [Dated editorial readings](source-audit.json) · [Field comparisons](source-audit-comparison.json) · [Review protocol](source-audit.md)

The preidentified empty control at 039 produced a completed image response with total 40.000, cash 50.000 and change 10.000. The PNG contained 28,800 white pixels and no other colors. The matched transcript reader marked all three fields absent. The original CORD photograph includes merchandise and a card-payment field outside this study's price-word mask. The observation concerns the excerpt that actually went into the request. [Saved amounts](runs/pilot/150-receipt039-scan/response.txt) · [Source binding in the run record](runs/pilot/150-receipt039-scan/result.json) · [Blank and inked controls](../055-empty-receipt/README.md)

## The 100-receipt paired result

| Whole receipt criterion | Both readers matched | Image only | Transcript only | Neither | Undetermined |
|---|---:|---:|---:|---:|---:|
| Published strings, punctuation included | 85 | 2 | 7 | 6 | 0 |
| Published values under registered numeric normalization | 91 | 3 | 1 | 5 | 0 |
| Fields supported by the printed excerpt | 96 | 2 | 1 | 0 | 1 |

Against the printed-field reading, the image reader matched 98/99 assessable receipts and the transcript reader 97/99. In both image-only cases the flattened rows separated labels from their figures. On 045 the transcript assigned zero to cash instead of change. On 096 it omitted the final total. The transcript-only case was the blank image 039. The clipped labels on 079 left all three roles undetermined. Counting each receipt once preserves the pairing and shows why the printed and published criteria differ. [Paired results and each field comparison](evaluations/pilot-paired.json) · [Image 045](crops/receipt045.png) · [Image 096](crops/receipt096.png) · [All reviewed mismatches](page-readings.json)

The first six public-numeric disagreements triggered 12 matched repeats. Both presentations again followed the printed fields on 018, 027 and 095; 079 remained undetermined from its image. On 045 the repeated transcript again booked zero to cash rather than change. On the blank image 039 a second scan reply returned 97.454, 100.000 and 2.546. The matched transcript again marked all three fields absent. The 12 repeats are scored independently of the 200 pilot postings. [Repeat pairs](evaluations/repeat-paired.json) · [Second blank-image response](runs/repeat/10-receipt039-scan/response.txt)
