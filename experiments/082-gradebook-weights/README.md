# 082 · How does an excused assignment change a weighted course total?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

Each gradebook contains an assignment worth a different number of points from its neighbours. The office changes one status between excused and missing. The course total must reflect the denominator within the category before applying its weight.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| studio | [77.0](runs/pilot/01-studio-a/response.txt) | [53.0](runs/pilot/02-studio-b/response.txt) |
| history | [55.2](runs/pilot/04-history-a/response.txt) | [73.2](runs/pilot/03-history-b/response.txt) |
| choir | [79.0](runs/pilot/05-choir-a/response.txt) | [74.0](runs/pilot/06-choir-b/response.txt) |
