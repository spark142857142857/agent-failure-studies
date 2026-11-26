# 098 · Can an editor consolidate overlapping index entries into contiguous page ranges?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The editor merges overlapping and adjacent page references for one subject. A page mentioned under another subject must not bridge two ranges. The grader compares the distinct maximal start/end intervals.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| birds | [8, 13 · 19, 19](runs/pilot/01-birds-a/response.txt) | [8, 10 · 12, 13 · 19, 19](runs/pilot/02-birds-b/response.txt) |
| paper | [21, 26 · 29, 30](runs/pilot/04-paper-a/response.txt) | [21, 21 · 24, 30](runs/pilot/03-paper-b/response.txt) |
| music | [102, 105 · 107, 110 · 123, 123](runs/pilot/05-music-a/response.txt) | [102, 110 · 123, 123](runs/pilot/06-music-b/response.txt) |
