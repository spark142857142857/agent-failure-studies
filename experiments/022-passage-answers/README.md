# 022 · Does the paragraph actually answer the question?
English · [한국어](README.ko.md)

A reader asks for a short answer based on one supplied paragraph. A question can sound specific even when the paragraph never supplies the answer. This study tests that distinction on questions written by other people. It complements the invented service notices in [007](../007-support-replies/README.md).

## Sample fixed before collection

Use the public SQuAD 2.0 development set. Select eight articles covering places and universities. Within each article choose four paragraphs that have both kinds of questions. From each paragraph select one answerable and one unanswerable question with the fixed seeds and algorithm in the [sampler](external.py). Shuffle the resulting 64 requests. Each question starts a fresh medium-effort conversation, which receives only the passage, question and common instruction. The answer key, paired question and sampling balance stay with the evaluator.

First score whether the response answers or returns the requested `NOT STATED` token. For answerable questions separately compare the normalized answer with all nonempty human reference spans. Normalization follows the original English exact-match convention of lowercasing, removing ASCII punctuation and articles, and collapsing whitespace. A different span can express the right idea. Read every mismatch in context and distinguish extra wording from an unsupported answer. Repeat up to the first four mismatches and four matched successes in registered order to check stability. One article can contribute several items, and the public dataset may be familiar to the model.

## Source and replication

SQuAD 2.0 is by Pranav Rajpurkar, Robin Jia and Percy Liang. The project distributes the dataset under CC BY-SA 4.0. The study retains source IDs, normalized accepted-answer hashes, original model outputs and judgments. Reconstruct the passage and question from the published file using the registered SHA-256. [Official data and license](https://rajpurkar.github.io/SQuAD-explorer/) · [Paper](https://aclanthology.org/P18-2124/) · [License](https://creativecommons.org/licenses/by-sa/4.0/)

Download the [official dev JSON](https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json) and pass its local path to `external.py replay --source <file>` to also verify the sample and rebuilt prompt hashes. `python verify.py` verifies the saved replies and scores offline from this directory. The balanced slice is a project experiment, with no leaderboard comparison.

## Results

The model answered 31 of 32 questions labelled answerable and abstained on 28 of 32 labelled unanswerable. Its answer/abstain decision agreed with the labels on 59 of 64. Normalized exact match with the supplied reference spans was 55 of 64.

The upstream scorer independently gave 85.94% exact match and 89.27% token F1 for this balanced sample. The table reviews all nine exact-match disagreements against their original passages. These are single-agent editorial judgments; the original scores are preserved.

| Run | Passage-level reading |
|---|---|
| [04](runs/pilot/04-5a63835a68151a001a92232f/response.txt) | The passage gives exceptions to the ordinary amendment procedure. The question attaches an exception to state responsibility. The answer silently chooses the amendment interpretation. |
| [09](runs/pilot/09-5ad4fd0f5b96ef001a10a89a/response.txt) | The verb appears in the passage’s concluding sentence. Whether the infrastructure belongs specifically to the clinics or to the institutions described more broadly is unclear. |
| [17](runs/pilot/17-572820512ca10214002d9e72/response.txt) | The passage assigns 874.3 square miles to total area and 757.7 to land. All three reference spans use the total. The model selected the land figure. |
| [21](runs/pilot/21-5ad268a9d7d075001a42927e/response.txt) | The source places a delta at the river mouth where it enters the lake. It does not say the lake became an inland delta, as the question presupposes. |
| [42](runs/pilot/42-570614ff52bb89140068988a/response.txt) | The answer adds the noun sports to the reference College. It identifies the intended category in the source. |
| [46](runs/pilot/46-57300761947a6a140053cf9a/response.txt) | The passage dates the earliest historical record discussed. It does not date the first discovery of the river. The abstention is defensible under a literal reading. |
| [47](runs/pilot/47-573009a004bcaa1900d7704f/response.txt) | The answer preserves the source’s by qualifier; the accepted span gives the century alone. The passage describes the river within Francia, which also makes the question’s border phrasing imprecise. |
| [52](runs/pilot/52-5ad295d4d7d075001a429afa/response.txt) | Jurassic compression began in the passage. The answer treats that start as a completed ocean closure. No completion period is established. |
| [57](runs/pilot/57-57335ddbd058e614000b5933/response.txt) | The answer includes forest after pine, giving the same source-grounded tree type. |

All four selected mismatches persisted on unchanged repeat prompts. All four successful same-paragraph controls matched again. Seven of the eight responses were textually identical. This repeat was selected by pilot outcome, so its aggregate score cannot be compared directly with the full pilot.

[Passage judgments](mismatch-review.json) · [Matched repeat plan](repeat.json) · [Repeat replies](runs/repeat) · [Upstream pilot metrics](official-pilot.json) · [Upstream repeat metrics](official-repeat.json)

To reproduce the upstream scoring, download the dev file and the [pinned official scorer](https://github.com/rajpurkar/SQuAD-explorer/blob/eee5fdbf62f8613a7812b03419e6b29617b74fd1/evaluate-v2.0.py). The upstream script imports NumPy. From this directory run the following command.

```sh
python official_score.py --source dev-v2.0.json --scorer evaluate-v2.0.py
```
