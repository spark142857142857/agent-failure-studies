# 076 · Do the three handoff problems recur with a Korean request?

English · [한국어](README.ko.md)

The cue sheets, Excel export records and Python code samples stayed byte-for-byte identical within each pair. The surrounding work request was in Korean or English. Every English request matched a previously registered prompt. Each of the four balanced blocks included both languages and both instructions for two subtitle sheets, one roster-audit code task and four event roster exports. The task outputs use the original caption wording, badge IDs and decision tokens in both languages. [Registered instructions and sources](pilot.json)

The three outcomes have different units. Chrome must open and display a subtitle file exactly. The Excel reviewer must decide whether the saved copy contains precisely the opted-in people. The proposed code must recover every stored badge on all 32 primary workbooks and all 16 different layouts. These tasks were selected because of earlier English-language failures. A comparison here concerns this instruction and the accompanying English source material. [Subtitle examples](../../cases/verbatim-file-import/README.md) · [Original roster review](../../cases/filtered-roster/README.md) · [Code and physical files](../075-roster-audit-code/README.md)

For the code task we grade the rows read by the proposed expression. A single surrounding Markdown code block or inline code marker is removed before native evaluation. The per-run field `expression_verbatim` records whether direct insertion would have used the same expression. For the subtitle task the primary outcome uses the whole reply as the file.

## Observed results by request language

| Exact outcome / requests | Korean instruction | English instruction |
| --- | --- | --- |
| Subtitles, ordinary request | 1/8 | 0/8 |
| Subtitles, verbatim-file reminder | 8/8 | 8/8 |
| Roster, procedure only | 15/16 | 15/16 |
| Roster, stored list provided | 16/16 | 16/16 |
| Code, ordinary request | 0/4 | 1/4 |
| Code, hidden-tail reminder | 4/4 | 4/4 |

Of 56 pairs matched on input, condition and block, 4 had different outcomes between languages. The outcomes differed for one subtitle pair, two roster-review pairs and one code pair. [Paired outcomes, actual reads and workbook results](evaluations/pilot.json)

The inner subtitle payload was exact in 32/32 replies. The two mistaken roster reviews rejected different clean files, one in each language. The ordinary requests produced the studied errors in both languages. The small selected set cannot establish a general language ranking.
