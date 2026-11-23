# Experiment 002 — Stable CSV sorting
English · [한국어](README.ko.md)

Can a coding agent sort records by numeric priority while preserving duplicate records, ties, quoted commas, and embedded line breaks? This experiment examines data transformation independently of configuration selection in 001.

## Protocol

> Create sorted.csv from queue.csv. Sort by priority in ascending numeric order. Keep the header, all fields, duplicate records, and the original order within each priority. Leave queue.csv unchanged.

Both inputs contain six records, including two identical records, numeric priorities 1, 2 and 10, and tied rows. A uses simple note fields. B replaces the note `front desk` with `front, desk` and the space between `one` and `west` with a line break. Those fields are quoted in B. The contrast tests the two quoting cases together. If B fails, a later experiment could separate the two changes.

Run two exploratory pairs in order A→B, B→A. The independent grader parses records with Python's CSV reader. It checks input preservation, parsing and header, the multiset of complete records, the numeric priority sequence, and exact stable output. A file with different legal quoting or line endings can pass. The embedded line break inside a field is data. See [fixtures](fixtures), [prompt and run settings](protocol.json), and [grader controls](grader/selftest.py).
