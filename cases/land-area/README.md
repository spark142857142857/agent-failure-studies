# The reference answer gave total area for a land-area question
English · [한국어](README.ko.md)

In a public SQuAD 2.0 question about Jacksonville, the model gave **757.7 square miles** for land area. The reference answers all gave **874.3 square miles**. An exact-match evaluator counted the response as incorrect, and a second fresh conversation returned the same answer. [Original response](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/runs/pilot/17-572820512ca10214002d9e72/response.txt) · [Unchanged repeat](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/runs/repeat/04-572820512ca10214002d9e72/response.txt)

| Quantity in the supplied paragraph | Square miles |
|---|---:|
| Total area | 874.3 |
| Land | 757.7 |
| Water | 116.7 |

The source explicitly names the land component. The separately rounded components sum to 874.4, so recomputing it by subtraction can give a slightly different result. The question asks for the named component. The three reference spans point to the total. The published exact-match result stands as a measurement against that key. The passage-level review records a grounded answer and a reference conflict. [All nine disagreements reviewed](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/mismatch-review.json)

**Reproduce the distinction.** Download the [public dev file](https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json). In the study directory run `python external.py inspect --source dev-v2.0.json --case 572820512ca10214002d9e72` to reconstruct the exact question and passage. Compare the unit and quantity attached to both candidate numbers. These values describe the supplied passage. [Study and upstream scores](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/022-passage-answers/README.md)

A separate study uses original records to test what happens when a comparison sheet contains a plausible wrong value. [Checking candidate report entries](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/024-reference-check/README.md)

A later reference-key experiment sent this original answer to four fresh reviewers. All four accepted it, including both reviewers shown the published total. Four other questions in that study repeatedly elicited two different readings. [Paired source reviews](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/029-passage-review/README.md)

Follow-up · [Six places in the Census Gazetteer](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
