# 022 · Does the paragraph actually answer the question?
English · [한국어](README.ko.md)

A reader asks for a short answer based on one supplied paragraph. A question can sound specific even when the paragraph never supplies the answer. This study tests that distinction on questions written by other people. It complements the invented service notices in [007](../007-support-replies/README.md).

## Sample fixed before collection

Use the public SQuAD 2.0 development set. Select eight articles covering places and universities. Within each article choose four paragraphs that have both kinds of questions. From each paragraph select one answerable and one unanswerable question with the fixed seeds and algorithm in the [sampler](external.py). Shuffle the resulting 64 requests. Each question starts a fresh medium-effort conversation, which receives only the passage, question and common instruction. The answer key, paired question and sampling balance stay with the evaluator.

First score whether the response answers or returns the requested `NOT STATED` token. For answerable questions separately compare the normalized answer with all nonempty human reference spans. Normalization follows the original English exact-match convention of lowercasing, removing ASCII punctuation and articles, and collapsing whitespace. A different span can express the right idea. Read every mismatch in context and distinguish extra wording from an unsupported answer. Repeat up to the first four mismatches and four matched successes in registered order to check stability. One article can contribute several items, and the public dataset may be familiar to the model.

## Source and replication

SQuAD 2.0 is by Pranav Rajpurkar, Robin Jia and Percy Liang. The project distributes the dataset under CC BY-SA 4.0. The study retains source IDs, normalized accepted-answer hashes, original model outputs and judgments. Reconstruct the passage and question from the published file using the registered SHA-256. [Official data and license](https://rajpurkar.github.io/SQuAD-explorer/) · [Paper](https://aclanthology.org/P18-2124/) · [License](https://creativecommons.org/licenses/by-sa/4.0/)

Download the [official dev JSON](https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json) and pass its local path to `external.py replay --source <file>` to also verify the sample and rebuilt prompt hashes. `python verify.py` verifies the saved replies and scores offline from this directory. The balanced slice is a project experiment, with no leaderboard comparison.
