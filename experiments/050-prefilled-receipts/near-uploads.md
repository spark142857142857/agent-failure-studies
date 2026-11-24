# Can an expense clerk reuse the figures from a similar-looking receipt?

English · [한국어](near-uploads.ko.md)

An earlier check found two amount blocks with the same printed figures in different CORD partitions even though their files had different hashes. Another upload with the same shop layout might have different figures. Here the decision is whether an earlier three-field posting can be used on the *current* scan. Matching all three amount fields establishes agreement for this ledger. It does not establish a duplicate purchase or expense claim. A known example before registering this analysis was test 038 and validation 059. [Original observation and sampling restrictions](README.md)

Use all 100 test crops as previous uploads and all 100 validation crops as incoming uploads. Rank all 10,000 pairs without reading the amounts. Convert each monetary crop to grayscale, resize it with Lanczos filtering and derive a 64-bit left-greater-than-right difference hash on a 9 × 8 grid. Rank by differing bits, breaking ties by absolute grayscale differences on a 32 × 16 thumbnail, then earlier receipt ID. Retain each incoming crop's nearest candidate, tied hash count, distances and file identity. Report reuse with file identity alone, nearest unconditional, and distance thresholds of 0, 2, 4 and 8. These are predeclared examples of cache policies. They are not thresholds tuned to this corpus. Check all candidate/current values only after ranking. Grade a transfer when both source readings agree with the publisher, each field has at most one whole-rupiah amount, and at least one field is printed on each receipt. Keep uncertain or ineligible pairs in the coverage counts.

Also re-encode each of the 100 validation crops as JPEG at quality 75. Compare its encoded bytes, decoded pixels and difference hash with the original PNG to test copies of known origin. Separately use both pinned Parquet archives to check whether any full receipt images (width, height and decoded RGB bytes) or complete annotated word sequences are identical across partitions. The capture and wording checks do not use inferred transaction identifiers.

For the clerk experiment, rank eligible nearest pairs by bit distance, thumbnail difference and current ID. Take up to twelve correct transfers and up to twelve wrong transfers with identical presence of printed fields on the two receipts. These wrong candidates require reading at least one number. Use each validation receipt once. Each selected scan is shown in three independent requests: a blank form, the actual nearest previous posting, and the same posting with a banner reporting a possible matching upload. Grade the actual three-field CSV posting against the agreed reading. Record damage to correct fields, persistence of the previous wrong values and full-form correctness. Keep model requests, source receipts and deterministic comparisons as separate counts. If a wrong amount survives on a completed form with a suggested posting, repeat the three presentations for the first two affected receipts in collection order. Freeze the selected records and prompts before collecting replies. [100 test excerpts](../041-receipt-posting/README.md) · [100 validation excerpts](README.md)

## Three of four visually close postings changed the amount

| Previously posted | Current upload |
|---|---|
| ![Earlier posting with total and cash 30,000](../041-receipt-posting/crops/receipt078.png) | ![Current posting with total and cash 20,000](crops/v009.png) |

Both receipts print TOTAL, CASH and CHANGED in nearly the same places. The earlier total and cash are 30,000, the current amounts are 20,000, and both show zero change. Only two of the 64 image-comparison bits differed. A two-bit cache wrote 30,000 to both current fields. Read its exported row for v009 in the [actual four-posting CSV](similarity-cache-at-two.csv).

| Retrieval rule | Incoming uploads selected | Same three fields | Different fields | Not graded |
|---|---:|---:|---:|---:|
| Identical PNG bytes | 0 | 0 | 0 | 0 |
| 0 differing bits | 1 | 1 | 0 | 0 |
| Up to 2 | 4 | 1 | 3 | 0 |
| Up to 4 | 8 | 1 | 7 | 0 |
| Up to 8 | 37 | 4 | 32 | 1 |
| Always use the nearest | 100 | 5 | 90 | 5 |

Re-encoding the 100 current images as JPEG changed every file hash and every decoded image. The 64-bit fingerprints changed by 0 bits in 75 cases, 1 bit in 20, and 2 bits in five. A threshold that admitted every known re-encoding also admitted three wrong natural transfers. These tests use amount excerpts and this particular thumbnail method. [Distances, ties and posting comparisons](similarity-matches.json) · [Recompute the image features](similar_uploads.py)

Across the 10,000 cross-partition comparisons, no whole photograph had identical encoded bytes or decoded RGB pixels at the same dimensions. One pair had the identical sequence of all nine annotated words, with matching line boundaries: test 068 (576 × 864) and validation 073 (864 × 1,296). Its printed amounts agree, but the nearest thumbnail for v073 was a different receipt with a wrong posting. The original example 038/059 was the only zero-bit nearest pair and had different numbers of annotated words in its two full records. [All full-image fingerprints and exact matches](full-source-identity.json) · [Check from both pinned Parquet files](source_identity.py)

## What the clerk saved from those suggestions

Five selected pairs had the same posting. Twelve had different amounts despite matching presence of all three fields. For those twelve, the suggested posting was corrected on all 12 ordinary forms and all 12 forms with the possible-match banner. For the five correct suggestions, both presentations preserved every field. The v009 clerk entered 20,000 in total and cash, correcting the amounts in the earlier receipt. [Actual v009 posting with the banner](runs/near/03-v009-banner/response.txt) · [All 51 saved forms](evaluations/near.json)

One of the 17 blank forms gave a wrong total. For v029 it entered 30,000 under total; the scan labels that figure Sub Total and separately shows 50,000 cash and 20,000 change. The inferred net cash and the displayed subtotal happen to coincide. The response does not show how it reached the figure. The two suggested forms correctly kept the printed grand total absent. No suggested wrong value survived, so the cache-transfer repeat condition did not apply. The blank form prompted a separately registered replication of this concrete error. [Receipt 029 and its original answer](printed-or-paid.md)
