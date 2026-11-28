# A 30-foot limit entered the register as 303 feet

[한국어](README.ko.md)

Yellowstone's 2027 comparison prints 30 with a superscript 3 beside Slough Creek. A plain-text extraction placed the two numbers next to each other. Asked to enter the limit and footnote in separate fields, one reader wrote 303 feet and left the note blank. The park uses note 3 to qualify the 30-foot listing. [Park comparison and footnotes](https://www.nps.gov/yell/planyourvisit/campgrounds.htm) · [Original cell components](../../experiments/park-counter/vehicle-limit-cells.json) · [Submitted row](../../experiments/1186-campground-footnote-import/runs/plain-export/10-slough-creek/response.txt)

On the second reading of Slough Creek the agent recovered 30 and note 3. On both readings of Pebble Creek, a cell containing only superscript 2 became a two-foot limit. The park table lists a footnote about the pull-throughs there without a numeric limit. Across two passes over eleven campground rows, the plain export produced three incorrect numeric limits. Preserving the superscript tags produced all 22 printed number and note pairs correctly. This checks transcription of a particular published edition. [Plain export receipts](../../experiments/1186-campground-footnote-import/evaluations/plain-export.json) · [Tagged export receipts](../../experiments/1186-campground-footnote-import/evaluations/tagged-export.json)

In twelve fresh lookup requests the reader received the joined cell and the park's comparison link, with access to the publisher. All twelve returned the printed limit and footnote in their proper fields. [Publisher-lookup results](../../experiments/1186-campground-footnote-import/evaluations/publisher-link.json)
