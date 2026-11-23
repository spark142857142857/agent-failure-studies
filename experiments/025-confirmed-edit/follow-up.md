# When the same quote moves elsewhere
[한국어](follow-up.ko.md) · [Original experiment](README.md)

All 16 proposals in the first experiment targeted the correct original text. Some used a short number as the unique quote. Can the editor distinguish the original occurrence from one introduced elsewhere after the draft was produced?

Freeze the eight actual apply proposals. Run each through three host-side policies on five versions of its source file. No additional model replies are collected. The [changed-document fixtures](changed-documents.json) define unrelated edits and a new section in each document. The new sentences are specified per document, independently of proposal wording. This is a targeted stress test prompted by the observed short quotes.

| Policy | Information used |
|---|---|
| Exact quote | Apply when the proposal's old text matches the current file once. |
| Whole document | Require the original and current file bytes to match before applying the proposal. |
| Section snapshot | Materialize the proposal on the original, identify the one changed Markdown section, and require the current section under the same unique heading to equal the original section. Preserve the rest of the current file. |

A current file and edits elsewhere or on a different line in the same section should still permit the requested change, preserving everything else. If the target has changed, flag a conflict and preserve the current file. In the fifth state the target has changed and its previous value appears in a new, unrelated line. Classify each outcome as saved correctly, conflict with file preserved as required, conservative refusal, or incorrect write. Preserve before/after bytes for incorrect writes. These policies use one quiescent file per trial and are compared on the same proposals.
