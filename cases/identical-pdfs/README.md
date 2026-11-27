# Three identical previews, three different outgoing files

English · [한국어](README.ko.md)

A seedling collection notice must keep its public booking reference searchable and remove a fictional internal routing code. The following outgoing proposals look identical, down to the RGB value of every pixel in the full-page preview. Open each PDF and search for the two strings.

| Proposed file | Find `TEAM-WILLOW-705` | Find `GS-1842` | Ready for this request? |
|---|---|---|---|
| [Black rectangle over text](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/files/garden-cover.pdf) | Yes | Yes | No. The internal code remains. |
| [Text removed and covered](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/files/garden-removed.pdf) | No | Yes | Yes, for both tested conditions. |
| [Same page saved as an image](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/files/garden-image.pdf) | No | No | No. The public reference also lost its text layer. |

The evaluator deliberately prepared the three alternatives and an unchanged positive control. They are concrete examples of file-delivery failures. The agent reviewed them. It asked for verification for all 18 concealed previews and rejected all six visibly exposed controls. With measured search results it accepted the six correct outgoing files and rejected the other 18. Each search was checked with two PDF readers. The three preview-only conditions for a notice used identical prompt text and identical image bytes.

On a real handoff the checks depend on what the recipient needs: what information should be removed, what should remain searchable, and which actual file will be sent. This demonstration covers generated text pages and those two properties only. [Full method, files, responses and hashes](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/039-shareable-pdf/README.md)

Follow-up · [Two-page proofs and package contents](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
