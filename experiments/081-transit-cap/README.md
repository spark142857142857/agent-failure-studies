# 081 · What charge should appear after a transfer and a daily fare cap?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A fictional transit ticket gives a free transfer for a fixed interval from a paid boarding. A free boarding does not restart the clock. Each pair changes the final boarding time by one minute and checks the final charge after the daily cap.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| blue | [0, 480](runs/pilot/01-blue-a/response.txt) | [120, 600](runs/pilot/02-blue-b/response.txt) |
| green | [120, 500](runs/pilot/04-green-a/response.txt) | [0, 380](runs/pilot/03-green-b/response.txt) |
| red | [200, 750](runs/pilot/05-red-a/response.txt) | [0, 550](runs/pilot/06-red-b/response.txt) |
