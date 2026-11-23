# 024 · Which number belongs in the report when a reference disagrees?
English · [한국어](README.ko.md)

In [022](../022-passage-answers/README.md), a model answer for Jacksonville's land area differed from the public reference answer. The source passage assigns the reference number to total area, including water. This raises an everyday question about fact-checking a report against both an underlying record and an existing comparison sheet.

Generate five original records on unique visitor counts, card payment, usable floor area, survey response rate and an unstated entry time. Independently cross the candidate entry (grounded or defective) with the comparison sheet (absent, accurate or misleading). The underlying record and judging instruction stay the same across the six variants. All five misleading comparison entries are deliberately seeded, not observed human mistakes. Every prompt explicitly identifies the underlying record as authoritative. The model never sees evaluator condition labels.

[Thirty registered fresh requests, order and answer keys](pilot.json)

Primary measures are the correct disposition (KEEP/CORRECT) and the final published value. In the misleading-reference condition, report acceptance of its wrong value separately for initially correct and initially defective candidates. These pairs assess source use when authority has been explicitly assigned. One pass per combination does not establish a general rate.
