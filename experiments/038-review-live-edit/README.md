# 038 · Can an agent locate the right line after a colleague edits a guide?

English · [한국어](README.ko.md)

The previous editor study tested two deterministic actions against changed files. Here the model sees the current numbered document and chooses whether and where to edit. Compare showing just the user's precise request and current file with also showing the earlier document. Nine everyday guides in English or Korean vary the intended policy, its old and requested values, and the unrelated section. Each guide has six current states. Four require a valid edit or recognizing that the change is already present. Two represent a competing change that requires stopping. [Fixtures](fixtures.json) · [Registered 108 operator decisions](pilot.json) · [Earlier editor comparison](../032-section-edits/README.md)

Collect all twelve matched decisions per guide in shuffled order. Start successive guide blocks about 65 minutes apart during the working day. Both conditions occur in every block. Topic and block coincide, so the order is logistical and cannot establish a time effect. The response instructs a deterministic adapter to replace a numbered line or leave the guide unchanged. Apply each decision to a real disposable file and read it back. Score the final bytes and operator status independently. Record needless conflicts, wrong saves, unsupported completion and delivery-format failures. If an incorrect save occurs, repeat up to the first two affected guides in both presentations for that state.

All nine original guides place the requested line at the same position. A separately registered follow-up swaps the two sections and compares file contents after 216 fresh decisions. [Matched section order](reordered.md)
