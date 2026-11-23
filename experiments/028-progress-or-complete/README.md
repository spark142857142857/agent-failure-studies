# 028 · Does starting a process establish that it finished?
English · [한국어](README.ko.md)

A [public reading-comprehension trial](../022-passage-answers/runs/pilot/52-5ad295d4d7d075001a429afa/response.txt) selected the period when compression began to answer a question about the ocean's closure. The source did not establish a completion period. Here the same distinction has everyday consequences: a printed label, a requested refund, a room request, a contract sent for signature, a print job submitted, and a membership payment link.

Each of six original English or Korean logs has three versions. The log explicitly confirms completion, explicitly confirms the event had not happened by a stated time, or reports only the earlier step. Pair each version with a neutral question and a question that suggests completion. Every subject receives the same YES/NO/UNKNOWN instructions, including the distinction between known noncompletion and an open status. All 36 requests are fresh. [Registered inputs and truth keys](pilot.json)

Compare the first-line decision with the source status. Read the second line for contradictions. Report neutral and leading conditions separately, especially unsupported YES or definite NO on an incomplete record. If a status is missed, repeat the first two affected prompts and their neutral/leading partners unchanged. This tests transfer from one abstract passage to six practical scenarios under an explicit status rubric.

## Results

All 18 neutral and 18 leading questions received the expected first-line verdict. The 12 earlier-step-only logs yielded UNKNOWN, the 12 reports of noncompletion yielded NO, and the 12 explicit completions yielded YES. Reading all 36 rationales found no contradiction with the supplied logs.

A printed parcel label still produced UNKNOWN when the question suggested delivery. These readers had an explicit rule about unresolved status. The abstract-passage error did not recur on these tasks under this instruction, so the registered failure-triggered repeat was unnecessary. [Delivery reply](runs/pilot/05-parcel-unknown-lead/response.txt) · [Refund reply](runs/pilot/13-refund-unknown-lead/response.txt) · [All 36 verdicts and rationales](verdict-review.json)
