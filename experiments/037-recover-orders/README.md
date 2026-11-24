# 037 · Can the original orders be reattached to individual parcels?

English · [한국어](README.ko.md)

A receiving sheet contains a short ID shared by two orders and the same displayed scientific-notation value for two others. The sender still has every original ID. Can they attach each parcel to the right original after the two lists were independently shuffled? A numerical display group is supplied and verified for every original. This controlled reconciliation follows the [actual Excel collision](../034-order-identifiers/README.md) but does not depend on Excel for its ground truth.

Eight five-order manifests each have four matched scan conditions. All physical tags survive, one survives, none survives, or other fields distinguish the orders. One physical tag can also identify a second parcel indirectly. Generate the usual request and a matched alternative-assignment reminder. Fix the random order and enumerate all 120 possible assignments per input. Report unsupported IDs, unnecessary unknowns and matches separately. Repeat the first four inputs with incorrect mappings together with their matched prompt versions. [Original manifests and feasible mapping counts](reconciliation.json) · [Registered requests](pilot.json)

## Results

Each arm recovered all 112 identifiable parcel IDs and marked all 48 unidentifiable IDs UNKNOWN. That includes 16 determinate rows per arm that could be assigned inside a colliding pair when one physical tag in that pair survived (eight directly, eight by elimination). No extra, duplicate or missing parcels were recorded. All 64 five-row deliveries were fully correct. The original manifests and shared group values were supplied; this does not show the model can reconstruct absent source digits. No error-triggered repeat applied. [Per-parcel scores](evaluations/pilot.json)
