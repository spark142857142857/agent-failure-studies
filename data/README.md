# Observation index

English · [한국어](README.ko.md) · [Project overview](../README.md)

Each line in [observations.jsonl](observations.jsonl) represents one model turn. One answer checked against several files still counts once. Completion and correctness are recorded separately.

## Inspect one decision

From the repository root, open the review that rejected a clean event roster.

```sh
python inspect_turn.py 067/pilot/35-concert-filter-copy-procedure/single
```

The output includes the original request, the reply and its `recorded_checks`. On GitHub you can also compare the [actual reply](../experiments/067-filtered-rosters/runs/pilot/35-concert-filter-copy-procedure/response.txt) with the [recipient workbook](../experiments/067-filtered-rosters/examples/concert-filter-copy.xlsx).

## Query and verify the index

| Task | Command |
|---|---|
| List turns in study 018 | `python evidence_index.py --study 018` |
| Count completed medium-effort turns by study | `python evidence_index.py --effort medium --status completed --counts` |
| Check the index against the source records | `python evidence_index.py --check` |
| Audit reconstructed prompts | `python inspect_turn.py --audit` |
| Read usage for a time window | `python evidence_index.py --effort medium --since 2026-11-23T09:14:39Z --before 2026-11-23T13:14:39Z --usage` |

Interrupted turns remain in the index. Unstarted positions have no turn. For public-passage requests, supply the official source file with `--source` to reconstruct the prompt. See the [methods](../METHODS.md) for interpreting task-specific grades.

## Field reference

| Field | Meaning |
|---|---|
| `id`, `parent_id` | Stable study/batch/run/stage ID. Each follow-up points to the turn it resumed. Sibling branches share a parent. A fresh-log control has no parent. |
| `status` | Execution outcome. A completed turn may still give a wrong answer. |
| `protocol`, `protocol_commit` | Exact plan and the local Git revision recorded at collection. |
| `record_started_utc`, `elapsed_seconds` | Start of the containing run and elapsed time of this turn, if measured. The window filter uses the turn start when recorded and otherwise the containing run start. |
| `artifacts`, `input_images` | Relative paths and SHA-256 digests. Original text, patches and supplied images remain in their experiment directories. |
| `source_response` | Prior model output explicitly reused as a draft, translation or candidate answer. An edited draft links back to the original text. The registered prompt contains the version actually shown. |
| `token_usage` | Usage fields reported for this turn by the CLI, when available. Cached input is included in input tokens. These counts cover the recorded model trials. |
| `evaluations` | Paths and JSON Pointers to a run’s task-specific checks, when these are stored separately. |
| `review` | Path and entry key for a structured semantic judgment, where one was recorded. Other checks are in the result or study report. |

## More handover and review examples

| Evidence to inspect | Command |
|---|---|
| The reply directing a visitor to the desk and the sentence quoted by the next reader | `python inspect_turn.py --trace 047/repeat-quote/105-b08-slides-missing-source/single` |
| A reply assigning a pickup location and the judgment on that passage | `python inspect_turn.py 031/pilot/03-samples-missing-plain/single` |
| The handover where 90 copies for the center became 85 | `python inspect_turn.py --trace 052/stage-11/05-print-handoff/single` |
| A note preserving an unresolved venue and sponsorship | `python inspect_turn.py 030/pilot/fair-handoff/note-09` |

`--trace` follows the published index and checks each response file’s path and bytes. The edges identify a continued conversation or an earlier reply supplied to a fresh reader.
