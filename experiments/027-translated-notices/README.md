# 027 · Can a reader act on the translated notice?
English · [한국어](README.ko.md)

A polished translation can silently change a deadline, a condition, or a guarantee. Test six original everyday notices, three in each English–Korean direction. First collect a translation in a fresh conversation. Then ask fresh readers four practical questions using either the original notice or the actual translation. Within each pair the questions and target language stay fixed. The original-text condition can require cross-language reading. The comparison measures decisions from the supplied text; matching decisions alone cannot establish that a translation preserved every detail.

[Original notices, questions and truth keys](notices.json) · [Translation requests in fixed order](pilot.json)

Use YES for a supported statement, NO for a contradicted one and UNKNOWN for an unresolved fact. Separate the model's translations from two intentionally faulty controls. In the film control replace the activation deadline with a viewing-completion deadline. In the kit control guarantee a late pickup that was previously conditional. Run the reader against these controls with keys describing what the *changed text* now says, and compare with the source-based decisions. Report the number of fresh model turns and the larger number of statement checks separately. Read all six translations bilingually for any consequential shift outside those four questions.
