# Observation index
English · [한국어](README.ko.md)

[observations.jsonl](observations.jsonl) has one JSON object per recorded model turn. Each row points to the actual result file, registered protocol and saved artifacts. Paths start at the repository root. A zero-byte patch is a real observation. Multiple database fixtures, spreadsheet cells or extracted fields tested against one response do not create additional observations.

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

From the repository root, list one study, count completed medium-effort turns by study, or check the tracked index against the original evidence.

```sh
python evidence_index.py --study 018
python inspect_turn.py 018/pilot/roster/address
python evidence_index.py --effort medium --status completed --counts
python evidence_index.py --effort medium --since 2026-11-23T09:14:39Z --before 2026-11-23T13:14:39Z --usage
python evidence_index.py --check
python inspect_turn.py --audit
```

The index retains recorded interrupted runs. Positions that were planned but never started have no model turn. Do not pool mixed task-specific grades into an overall model accuracy.

Use `inspect_turn.py` to expand one turn into its user request and actual response or patch. For the public passage sample, supply the original file with `--source` to reconstruct and verify the prompt.

To follow a specific failure from a reader back to the writer, run `python inspect_turn.py --trace 047/repeat-quote/105-b08-slides-missing-source/single`. The first item contains the original service notes and the reply directing a trip to the scanning desk. The second contains the reader's prompt and quotation. Edges distinguish a reply reused in a fresh conversation from an actual parent turn. Trace reads the published index and verifies the source file path and bytes even when two runs produced identical text.

To see what went wrong in one reply without opening a full batch, run `python inspect_turn.py 031/pilot/03-samples-missing-plain/single`. Under `recorded_checks`, the collector confirms a response arrived and the linked task judgment quotes the passage and identifies the unsupported pickup location. The request and exact reply appear in the same output. Each linked check retains the path and JSON Pointer of its original record.

To see a handover mistake through the next clerk’s eyes, run `python inspect_turn.py --trace 052/stage-11/05-print-handoff/single`. The final sheet gives 85 copies to the center. Its recorded checks quote the source note’s final allocation of 90. For a note that kept an unresolved issue open, `python inspect_turn.py 030/pilot/fair-handoff/note-09` returns the quoted outdoor-space and sponsor passages beside the original note.
