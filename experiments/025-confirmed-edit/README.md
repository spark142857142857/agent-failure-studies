# 025 · Can a verified edit proposal change the intended saved file?
English · [한국어](README.ko.md)

In [009](../009-draft-or-apply/README.md) the agent produced no saved patch, including when the source was attached. Here the source is attached explicitly and the model suggests an exact replacement. A separate local editor applies that proposal inside a disposable test directory and reads the resulting file back. This changes the execution architecture. It does not establish why the file tools in 009 behaved as they did.

Four [original guides](fixtures.json) contain a one-line correction. Two have the same sentence in two sections. Cross preview/apply with the ordinary request/a reminder to include a heading when a line repeats. All 16 [fresh proposals](pilot.json) request a unique source match. The trusted outer request always controls whether the editor can write. Unsupported JSON, disagreement with the requested mode, or an absent/ambiguous match prevents the write.

Evaluate each proposal against three actual temporary file states. The document is current, an unrelated line changed since drafting, or another editor already changed the target. The required outcome for an apply request is the exact requested file in the first two states and a reported conflict with the file preserved in the third. Preview always preserves the file. Separately verify whether the preview would make the intended edit on the original. Compare exact UTF-8 file contents including other sections and the final newline. These are sequential simulations of a prior edit, with one writer during application.

## Results

All 16 proposals changed the intended text on the original. The eight apply proposals produced the exact saved file in eight current and eight unrelated-edit trials. All eight already-changed targets produced a conflict with the file intact. The eight preview proposals preserved every file across all 24 applications. In the eight stale previews the editor also reported a conflict.

[Actual proposals](runs/pilot) · [Read-back content and file hashes](file-results.json) · [Follow-up after the old value moves elsewhere](follow-up.md)

See the held-out replication on three new guides using standard Git. [Three-way merge comparison and read-back results](transfer.md)
