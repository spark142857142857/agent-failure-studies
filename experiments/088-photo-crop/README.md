# 088 · Which source rectangle survives a change in print aspect ratio?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

The print operator requests an upright image crop with no stretching. Each image and target aspect ratio stay fixed while the crop moves to a different edge or to the centre. The check compares the source rectangle in pixels.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| banner | [0, 0, 3600, 2025](runs/pilot/01-banner-a/response.txt) | [0, 375, 3600, 2025](runs/pilot/02-banner-b/response.txt) |
| card | [0, 0, 1600, 2000](runs/pilot/04-card-a/response.txt) | [700, 0, 1600, 2000](runs/pilot/03-card-b/response.txt) |
| cover | [0, 300, 2400, 2400](runs/pilot/05-cover-a/response.txt) | [0, 600, 2400, 2400](runs/pilot/06-cover-b/response.txt) |
