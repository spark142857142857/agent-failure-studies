# Reading an Atlas result

English · [한국어](METHODS.ko.md) · [Project overview](README.md)

Each ID from 201 to 1000 registers one deliverable. Repeats keep the original ID. The extension report distinguishes observed delivery failures, source issues and ambiguity. [Adjudication and counts](reports/1000-tasks.md)

Read the original request alongside the delivered artifact and the check used to judge it. [Open one request in the observation index](data/README.md)

| Unit | How to read it |
|---|---|
| Case | A documented finding about a task. A case can trace an error to an agent reply, a delivery step or the reference used to grade it. |
| Study | One numbered investigation with a defined question. It can include a pilot, repeats and follow-up comparisons. |
| Model turn | One interaction with the model. Requesting a fresh answer to the same example adds a turn. |
| Check | An inspection of an existing answer or file. Applying one proposed expression to 48 workbooks yields 48 checks on that answer. |

## How to check a finding

For a structured response, inspect both its contents and its delivery format. Open the input, output and grader together. A missing header and an incorrect number call for different fixes. For a prose judgment, read the cited evidence in its original context and compare it to the case rubric. The semantic annotations are agent-assisted editorial judgments. The verification script checks evidence links and exact excerpts; people can disagree with the interpretation.

Interrupted attempts have no task-accuracy verdict. Elapsed time covers the CLI call and may include service or connection delays. It cannot identify a cause by itself. A saved patch or response can be regraded locally without credentials. Calling the model again is a new observation.

## Count a model turn separately from its checks

The Excel study applied six model formulas to 32 rows each. Six model turns generated 192 native cell observations. In the document-editing study a wrong-line write arose from a proposal combined with an editor’s policy after the file had changed. The proposal, current document and actual saved difference are separate evidence. [Excel checks](experiments/019-order-formula/README.md) · [Compared saving policies](experiments/025-confirmed-edit/transfer.md)

Preserve the score against an external key before adding editorial interpretation. For Jacksonville land area the published score counts the response as wrong, and the passage-level reading explains which named quantity the response selected. [Reference disagreement](cases/land-area/README.md)

Model names and effort levels are the settings requested from the CLI. Local checks compare those settings with the registered plan. These records do not measure quota consumption or independently attest to the service’s internal model routing.

## Follow information through a handoff

A correct text response can turn into an unusable delivery. Preserve the response bytes, open the file in the receiving application, save and reopen it, and check a property the recipient needs. Distinguish a changed display from changed stored data. In the order export, two original strings became the very same numeric cell value. In the PDF review, three pages rendered identically but file searches disagreed. The PDF counterexamples were deliberately constructed; the reviewer recognized the limits of each preview. [Excel comparison](cases/order-ids/README.md) · [PDF comparison](cases/identical-pdfs/README.md)

A fresh conversation can receive a previous operator's words without inheriting that operator's chat. The workday handover records link to the source note and hash the exact next request. By contrast the full-source arm receives the chronological user updates. Each pair has the same wall-clock schedule. This contrast tests access to original information at a handover. [Working-day protocol](experiments/030-shift-handover/README.md)

## What a pair can tell you

Pick a task and the decision a reader would make with its output. Write down the input, expected behavior, model setting and sequence before collecting replies. When a meeting is cancelled, the earliest free slot may change. When a table is sorted in the opposite direction, its monthly sum should stay the same. Both comparisons give a more precise question than asking whether a model is generally good at calendars or tables. This design draws on behavioral testing and small, meaningful changes to an example. [Ribeiro et al., CheckList (2020)](https://aclanthology.org/2020.acl-main.442/) · [Gardner et al., Contrast Sets (2020)](https://aclanthology.org/2020.findings-emnlp.117/)

An input pair represents one underlying scenario. When four scenarios each have two versions, report four pairs and eight conversations. A rerun on the same example can tell us if an observation recurs. A fresh example tests whether it transfers. Keep pilot, repetition and intervention counts separate. A pass on a small set applies to the examples tested.

## What the agent receives

The protocol and answer key live in the research repository. Text-only trials send the instruction and one input to a fresh conversation in an empty temporary directory. The prompt hash identifies those exact strings. For file-editing studies, the subject gets a temporary fixture; the grader runs outside it. A multi-turn study resumes the subject's own conversation. The run record identifies the requested model and reasoning setting. The original pilots used different settings from the medium-effort series; the project does not use those changes to rank settings.

## Using a result at work

Look for a check you can perform on your own output. For an order correction, reconstruct the last basket for the person who spoke. For a public notice, compare the date and the details attendees rely on. Follow an actual miss through a clean repeat before recommending a remedy. Test the proposed remedy on an example it was not written for.

When a checker supplies an incomplete reference, preserve what the model was shown. Reopen the same artifact through an independent reader, list the omitted records and report which verdicts change. In the roster study four file inventories changed and zero release labels changed. A separate model-writing task then tested whether fresh code would repeat the mistake. [Original and corrected inventories](cases/last-stored-row/README.md)

## Selecting a follow-up after study 200

Start with a decision someone will make from the result. If an organiser asks for a shorter event notice and then changes the date, check the new date alongside the original venue and packing list. The numbered catalog closed at 200. Select an existing study where a recipient received a wrong value, lost information or could not use a file. Register follow-up questions and changed grading criteria as named batches under that study. Preserve the original plan and verdict alongside the new evidence.

Repeat a miss under the same conditions, then try a proposed remedy on fresh material. If an operational time limit prevented a comparison, register a follow-up with enough time for both conditions. Include elapsed time in the success criteria when the task has a deadline.

## Collecting one fresh answer

From the repository root, use an authenticated Codex CLI. The first command collects a new response in a separate directory. The second regrades that response.

```sh
python text_trials.py run 004-calendar-gaps --position 1 --output-dir ../calendar-replication
python text_trials.py replay 004-calendar-gaps --position 1 --output-dir ../calendar-replication
```
