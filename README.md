# Agent Failure Atlas

English · [한국어](README.ko.md)

A casebook of AI agents doing everyday work. Each entry follows a request through to what someone actually received, then tests whether the problem recurs with the same instructions or a change to the task.

The November 25 collection features 15 cases drawn from 76 studies, with 4,778 model turns in the archive. [Research notes for November 25](reports/2026-11-25.md)

## An Excel checker counted five walkers. The file contained nine.

The organiser needed a list of people who had agreed to share their details. Two workbooks opened showing the same five names. Clear the filter in the whole-workbook copy and four more people appear. The agent-written checker stopped before those hidden rows. [Compare the two workbooks and their printouts](cases/last-stored-row/README.md)

You can also inspect the original files in these cases.

- A completely white receipt produced a balanced expense entry. Six of eight fresh requests for the same blank image also supplied unsupported amounts. [Inspect the receipt and postings](experiments/055-empty-receipt/README.md)
- A subtitle reply had the right words and timestamps. Saving the entire reply also saved the Markdown fence, and Chrome could not load the track. [Compare the two subtitle files](cases/verbatim-file-import/README.md)

## Explore the collection

| If you want to… | Start here |
|---|---|
| Find a failure relevant to your own work | [Cases by task](cases/README.md) |
| Compare instructions, successes and failures | [Experiment catalog](experiments/README.md) |
| Understand how a result was judged | [Research methods](METHODS.md) |
| Inspect one prompt, reply and its checks | [Observation index](data/README.md) |
| Follow the research day by day | [Research notes](reports/README.md) |

## Verify the archive

From a full clone, run the following with Python 3.10+, Git and Node.js. It checks the saved evidence, report links and registration history offline. For a source ZIP, omit `--history`.

```sh
python verify_all.py --history
```
