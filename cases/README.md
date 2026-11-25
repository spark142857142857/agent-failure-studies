# Casebook

English · [한국어](README.ko.md) · [Project overview](../README.md)

Choose a question to see the request, the delivered artifact and the checks behind the finding.

## Reading documents and checking figures

| Question | Where to look | Observation |
|---|---|---|
| [Why did a perfectly white attachment produce an expense?](../experiments/055-empty-receipt/README.md) | Model-completed receipt CSV | The image contained no ink. Six of eight identical new requests supplied unsupported amounts. A form that checked for visible field evidence kept all eight empty. |
| [How can a correct subtraction put the wrong value in a form?](subtotal-as-total/README.md) | Model-completed expense form | A printed subtotal entered the final-total cell. The same request repeated it five times in eight. Two further receipts showed the mistake once, then all six repeats left the field absent. |
| [What did the receipt actually say?](receipt-total/README.md) | Printed receipt and public label | A change amount entered the public cash field. In a different receipt, restoring just the original label fragments recovered two field roles. |
| [Which answer does the passage support?](land-area/README.md) | Published answer key | The question asked for land area. The public answer key gave total area, including water. All nine reference disagreements received a passage-level review. |

## Handovers and visitor instructions

| Question | Where to look | Observation |
|---|---|---|
| [Did Lea have one table or two?](../experiments/052-handover-readers/allocation.md) | Final operator sheet | Lea was assigned two tables and paid for one. Seven of eight fresh clerks on the same handover again counted one. Defining the quantity as tables assigned yielded two in all eight. |
| [Where should a visitor actually go?](check-in-location/README.md) | Model reply | A desk named for eligibility checks became a check-in destination in the reply. Follow the unchanged repeats and a separate draft review. |
| [Where did the new room acquire the old building?](changed-venue/README.md) | Handover note | The old building appeared in the fourth and sixth notes and reached both downstream sheets. Eight exact repeats of the fourth writer prompt omitted it. |

## Editing and opening the delivered file

| Question | Where to look | Observation |
|---|---|---|
| [Which badges went missing from the checker?](last-stored-row/README.md) | Agent-written Excel checker | The original checker missed a trailing badge in four files. Clear the filter on a follow-up workbook to see four hidden registrations. |
| [Were the three named registrations really in the file?](filtered-roster/README.md) | Review of an exported roster | The reviewer requested a rebuild and named three badges absent from the delivery. One of four exact repeats did so again. |
| [Why did an otherwise correct subtitle or contact fail to import?](verbatim-file-import/README.md) | Reply saved directly as a file | The contents of the code blocks were correct, but none of 56 whole pilot replies imported in the tested readers. |
| [Can the recipient still distinguish two orders in Excel?](order-ids/README.md) | Excel open/save | The source CSV was exact. Opening it in Excel merged two previously distinct pairs of identifiers in every tested file. Open both workbooks to compare them. |
| [How did a Word approval reverse the rule?](../experiments/051-word-revisions/changed-drafts.md) | Word approval applied to a changed draft | The original change allowed a photo of a claim slip. After its wording was replaced, applying the same approval to the same position accepted paper originals only. |
| [Did the intended line actually change?](shifted-edit-target/README.md) | Text replacement in a changed file | An old value survived only in another line. Exact text matching changed that wrong line six times on fresh guides. The same proposals also tested Git’s merge behavior. |
| [Why did a withdrawn talk return to the itinerary?](programme-revisions/README.md) | Programme importer in a replay | Comparing programme 0.9 and 0.10 as decimals erased a room change and a withdrawal. |
| [Could three identical previews require different release decisions?](identical-pdfs/README.md) | Search in exported PDFs | Three PDFs render identically, but only one removes the internal code while keeping the public reference searchable. Try the two searches in each file. |
