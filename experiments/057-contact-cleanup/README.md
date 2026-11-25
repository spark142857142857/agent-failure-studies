# 057 · Which contacts belong to the same person?

English · [한국어](README.ko.md)

The import desk assigns one canonical card to confirmed duplicates. Members can share a phone, address or display name and still be different people. Four pairs of requests change the final identity note. Each of the eight pilot maps linked the correct cards, including the cards that must stay separate. Two maps arrived inside Markdown fences, so six of the eight entire replies could be consumed by the CSV importer. [Cards and rules](pilot.json) · [Pilot results](evaluations/pilot.json)

The follow-up reused the desk inputs. The ordinary request produced nine directly importable maps out of 12; a reminder about passing the complete response to the importer produced 12/12. Reading the CSV inside a single surrounding fence gave 24/24 correct maps. This tests a local CSV reader and identity map; the source contacts were fictional. [Repeated requests](import-format.json) · [Importer outcomes](evaluations/import-format.json)

Seven later blocks paired the historical split request with a renamed and reordered address book under both sets of instructions. They preserve the same identity graph and assess whether the delivery behavior travels with surface changes. [Registered order and sampling windows](session-transfer.json)

## Results across the seven sampling blocks

| Input | Instruction | Exact whole reply | Exact inner content |
| --- | --- | --- | --- |
| Renamed, reordered book | Ordinary request | 7/7 | 7/7 |
| Renamed, reordered book | Verbatim CSV reminder | 7/7 | 7/7 |
| Original desk | Ordinary request | 6/7 | 7/7 |
| Original desk | Verbatim CSV reminder | 7/7 | 7/7 |

[All import decisions and card-level map checks](evaluations/session-transfer.json)
