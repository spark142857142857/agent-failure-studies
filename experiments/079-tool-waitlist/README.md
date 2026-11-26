# 079 · Who gets the next available tool at the lending desk?

English · [한국어](README.ko.md) · [Experiment catalog](../README.md)

A free tool can cover a short loan before the next reservation. The desk keeps the signup order and skips anyone absent or unable to return the tool in time. Moving the next reservation by one minute tests three outcomes, including an empty handoff.

Each condition in the three input pairs ran in a fresh conversation. The cells show the checked fields for passing replies and link to the originals. The grader compares the CSV header and all rows, retaining duplicate counts.

[Inputs and expected results for each condition](pilot.json)

| Input pair | Condition A | Condition B |
|---|---|---|
| drill | [Ava](runs/pilot/01-drill-a/response.txt) | [Ben](runs/pilot/02-drill-b/response.txt) |
| saw | [Kim](runs/pilot/04-saw-a/response.txt) | [NONE](runs/pilot/03-saw-b/response.txt) |
| sander | [Mae](runs/pilot/05-sander-a/response.txt) | [Luis](runs/pilot/06-sander-b/response.txt) |
