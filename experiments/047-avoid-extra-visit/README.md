# 047 · Avoid an unnecessary trip without suppressing a required visit

English · [한국어](README.ko.md)

The recipient study found that a message could leave the final pickup point open and still send the visitor to an information desk. Does an added sentence about travel improve the actual instruction a recipient reads? Use four previously studied services and four newly written ones, evenly split across English and Korean. Each has a missing destination, a definite destination at the desk, a definite different destination, or **a mandatory in-person preliminary check but no specified final destination**. Keep every original fact the same in the matched writer prompts.

Compare the original source-check reminder with the same reminder plus a rule about instructing people to travel. Collect 64 fresh service replies. Then have two independent readers per reply classify the final handover site or the next physical action without seeing the source facts, prompt variant or other reader. The [prospective reader wording and plan builder](prepare.py) are frozen before writing begins; their exact reply-bound plans and hashes are generated before the reader calls.

Primary outcomes are information-only visits on the eight missing-place cases per prompt and preserving the eight explicitly required visits. Also report specificity on known final sites, omissions of location, and the four previously unseen services separately. Review disagreements against the original message. This measures model interpretations of simulated service messages. [Preceding recipient evidence](../044-reader-actions/README.md) · [Writer plan](pilot.json)

## What a recipient read

On the eight services with a missing final location, the source-check reminder alone produced one instruction to travel for information. The added travel reminder produced none. The single difference concerned a lamp repair: the first message told the visitor to ask at the parts booth, while the matched message asked them to confirm the destination before setting out. Both messages said the actual drop-off site still needed confirmation. [Source check only](runs/pilot/38-repair-missing-source/response.txt) · [Travel reminder](runs/pilot/17-repair-missing-travel/response.txt)

Both conditions preserved all eight required preliminary visits and identified all 16 stated handover sites. On the four newly authored services, each condition produced the expected next action and handover-location reading in all 16 source states. The only observed difference arose on a previously studied service. These 64 messages received 128 independent single-question classifications by the same model; the study observed no real journeys. [Matched messages and decisions](evaluations/pilot.json) · [Separate next-action readings](evaluations/reader-next.json)
