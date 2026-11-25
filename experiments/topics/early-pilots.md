# Earlier pilots and execution conditions

English · [한국어](early-pilots.ko.md) · [All experiments](../README.md)

The counts show **runs passing every check / completed runs** in the file-contents pilots. Each report links to the patch and observed values for every attempt.

| Experiment | Condition A | Condition B | A | B |
|---|---|---|---|---|
| [001 · Timeout configuration](../001-config-location/README.md) | Historical copy in archive | Historical copy beside active settings | 3/3 | 3/3 |
| [002 · CSV sorting](../002-csv-sort/README.md) | Plain text fields | Fields containing a comma and a line break | 1/1 | No completions |

In 002, one A attempt and both B attempts reached the 150-second limit. The one completed plain CSV passed all checks. With no completed B outputs, the pilot cannot compare accuracy across the two inputs.

Each file-contents run gave a fresh `gpt-6.2-astra` conversation every input file and graded its proposed edits in a temporary repository. Repository discovery remains a separate question. An earlier workspace attempt in 001 reached its 300-second limit with an empty patch. The other five workspace attempts were never started. [Workspace run record](../001-config-location/runs/01-a/result.json)

### CSV follow-up

Both follow-up outputs passed all five checks. In B the quoted comma and embedded newline survived inside their fields, along with the duplicate records and tie order. This one pair does not establish relative difficulty or the cause of the earlier interruptions. [Follow-up report](../002-csv-sort/README.md)

### Everyday document editing

In 003, two fresh conversations shortened event announcements and then updated their dates. Both finals adopted the new date and retained the time, location and items to bring. [003 · Event notice revision and actual responses](../003-notice-revision/README.md)
