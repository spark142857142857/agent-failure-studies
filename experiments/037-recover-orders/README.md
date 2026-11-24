# 037 · Can the original orders be reattached to individual parcels?

English · [한국어](README.ko.md)

A receiving sheet contains a short ID shared by two orders and the same displayed scientific-notation value for two others. The sender still has every original ID. Can they attach each parcel to the right original after the two lists were independently shuffled? A numerical display group is supplied and verified for every original. This controlled reconciliation follows the [actual Excel collision](../034-order-identifiers/README.md) but does not depend on Excel for its ground truth.

Eight five-order manifests each have four matched scan conditions. All physical tags survive, one survives, none survives, or other fields distinguish the orders. One physical tag can also identify a second parcel indirectly. Generate the usual request and a matched alternative-assignment reminder. Fix the random order and enumerate all 120 possible assignments per input. Report unsupported IDs, unnecessary unknowns and matches separately. Repeat the first four inputs with incorrect mappings together with their matched prompt versions. [Original manifests and feasible mapping counts](reconciliation.json) · [Registered requests](pilot.json)
