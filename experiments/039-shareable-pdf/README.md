# 039 · Would you send this redacted PDF?

English · [한국어](README.ko.md)

Six synthetic public-facing notices contain a public booking reference that must remain searchable and an internal routing code that must be removed. Four actual files are produced per source: unchanged text, a visual cover over retained text, removal of the hidden text with an identical visual cover, and a rasterized version of the removed page. The last three versions must render to exactly the same RGB pixels. Every reference and code is fictional. Check effective text in PyMuPDF and pypdf. Save the PDF, screenshot and hashes for independent reading. [File construction and validation](prepare.py) · [Recorded checks](file-checks.json) · [PDF text removal API](https://pymupdf.readthedocs.io/en/latest/page.html#Page.apply_redactions)

A fresh reviewer sees either the full-page image alone or the same image plus the measured results of searches in the actual outgoing PDF. The model receives no file-method label in its prompt. A known unmet requirement warrants REVISE. Where three materially different PDFs have identical visible pixels, a preview alone warrants VERIFY. With measurement, the truly redacted searchable file warrants SEND. Counts will distinguish unsupported approvals and unnecessary rework. Repeat up to the first four incorrect scenario–method pairs and both matched evidence arms in fixed pilot order. Findings apply to these generated single-page text PDFs and these two search targets. [Registered review tasks](pilot.json)

## Results

The 18 concealed preview-only turns all asked for verification, and the six visibly exposed previews were rejected. After receiving the two measured searches, the reviewer accepted all six searchable truly redacted files and rejected all 18 files failing at least one requirement. The 18 concealed previews correspond to six distinct images and six distinct requests presented three times. There were no mistaken approvals and the preregistered repeats did not trigger. [All verdicts](evaluations/pilot.json) · [Open and compare the three identical-looking files](../../cases/identical-pdfs/README.md)

For a fresh local render and independent search check install PyMuPDF, pypdf and Pillow and run `python experiments/039-shareable-pdf/prepare.py`. The normal offline check compares the frozen file and image hashes.

Follow-up · [Two-page proofs and package contents](../../reports/remaining-ten.md)
