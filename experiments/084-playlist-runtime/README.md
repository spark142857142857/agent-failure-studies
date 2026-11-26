# 084 · When does the last track end after overlaps and pauses?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The programme operator needs the last audible time, including transitions. In each pair the same number of seconds represents either silence or an overlap between tracks. One playlist crosses midnight.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| gallery | [19:08:27](runs/pilot/01-gallery-a/response.txt) | [19:08:47](runs/pilot/02-gallery-b/response.txt) |
| late | [00:02:48](runs/pilot/04-late-a/response.txt) | [00:03:12](runs/pilot/03-late-b/response.txt) |
| class | [10:00:49](runs/pilot/05-class-a/response.txt) | [10:00:37](runs/pilot/06-class-b/response.txt) |
