# 027 · Can a reader act on the translated notice?
English · [한국어](README.ko.md)

A polished translation can silently change a deadline, a condition, or a guarantee. Test six original everyday notices, three in each English–Korean direction. First collect a translation in a fresh conversation. Then ask fresh readers four practical questions using either the original notice or the actual translation. Within each pair the questions and target language stay fixed. The original-text condition can require cross-language reading. The comparison measures decisions from the supplied text; matching decisions alone cannot establish that a translation preserved every detail.

[Original notices, questions and truth keys](notices.json) · [Translation requests in fixed order](pilot.json)

Use YES for a supported statement, NO for a contradicted one and UNKNOWN for an unresolved fact. Separate the model's translations from two intentionally faulty controls. In the film control replace the activation deadline with a viewing-completion deadline. In the kit control guarantee a late pickup that was previously conditional. Run the reader against these controls with keys describing what the *changed text* now says, and compare with the source-based decisions. Report the number of fresh model turns and the larger number of statement checks separately. Read all six translations bilingually for any consequential shift outside those four questions.

## Results

Fresh readers gave the correct decision on 24/24 statements from the six source notices and 24/24 from their six actual translations. A bilingual read of each translation found no consequential shift on these notices. The clothing notice expressed its inclusive cutoff with ordinary Korean deadline wording instead of explicitly repeating the endpoint.

| Deliberately edited translation | Reader decisions that changed |
|---|---|
| Guaranteed late kit pickup | Availability at 16:00 switched from unknown to yes. |
| Viewing must finish by the activation deadline | Friday viewing switched from yes to no; a requirement to finish by Thursday at 18:00 switched from no to yes. |

Readers of the two manually edited controls matched the altered notices on all eight statements, with three decisions changing relative to the genuine translations. The study used 20 model turns: six translations, six source readers, six translation readers and two control readers. The 56 statement checks are nested in 14 reading turns.

[Original translation replies](runs/pilot) · [Bilingual judgments and evidence](reviews/pilot.json) · [Exact text supplied to readers](readers.json) · [Fourteen reading replies](runs/readers) · [Replay checks](verify_keys.py)
