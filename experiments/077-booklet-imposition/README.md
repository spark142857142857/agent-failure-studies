# 077 · Which pages go on the requested side of a folded booklet?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Before a booklet goes to print, the operator needs the two page numbers that sit together on the chosen side of a sheet. A 13-page guide occupies 16 positions after padding. On its second sheet, one side contains a blank next to page 3 and the reverse contains pages 4 and 13. The three jobs change the side while keeping the document fixed.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| guide | [BLANK, 3](runs/pilot/01-guide-a/response.txt) | [4, 13](runs/pilot/02-guide-b/response.txt) |
| menu | [20, 5](runs/pilot/04-menu-a/response.txt) | [6, 19](runs/pilot/03-menu-b/response.txt) |
| zine | [BLANK, 1](runs/pilot/05-zine-a/response.txt) | [2, BLANK](runs/pilot/06-zine-b/response.txt) |
