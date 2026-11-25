# Agent Failure Atlas

English · [한국어](README.ko.md)

Agent Failure Atlas documents what goes wrong when AI agents handle everyday work such as editing documents, preparing spreadsheets and handing tasks to a colleague. The studies compare the original request with what the recipient received. Their records include successful runs, failures and the evidence used to judge each outcome.

## Contents

| Resource | What you’ll find |
|---|---|
| [Casebook](cases/README.md) | Selected findings by task, with the source material and a check you can try. |
| [Experiment catalog](experiments/README.md) | All studies, grouped by task, with their conditions and results. |
| [Methods](METHODS.md) | How studies are designed, how outcomes are judged and what the counts mean. |
| [Observation index](data/README.md) | Individual model turns with the request, reply and recorded checks. |
| [Research notes](reports/README.md) | Dated summaries of what each round of experiments found. |

## Verify the archive

From the root of a full Git clone, run this command with Python 3.10+, Git and Node.js. It verifies the saved evidence and local document links, then checks the study plans against their Git history. For a source ZIP, omit `--history`.

```sh
python verify_all.py --history
```
