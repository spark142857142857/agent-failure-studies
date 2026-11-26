# 078 · Which library volume belongs immediately after the returned book?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The shelving decision uses three ordered keys. A decimal class mark with a trailing zero keeps its value, while volume 10 comes after volume 9. The returned book moves relative to its neighbours in each pair. The map example also tests the end of the shelf.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| art | [L10](runs/pilot/01-art-a/response.txt) | [L2](runs/pilot/02-art-b/response.txt) |
| music | [M1](runs/pilot/04-music-a/response.txt) | [M4](runs/pilot/03-music-b/response.txt) |
| map | [R1](runs/pilot/05-map-a/response.txt) | [END](runs/pilot/06-map-b/response.txt) |
