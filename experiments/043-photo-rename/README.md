# 043 · Rename a copied photo album without mixing up the files

English · [한국어](README.ko.md)

A volunteer wants filenames to reflect when photos were captured. Copy time is the same for every file. Fifteen small original fixture albums store real EXIF DateTimeOriginal tags in JPEG bytes, including untagged photos. The pixels are synthetic; this task does not test image recognition. Two independent readers check the capture tags. For three base dates, exercise ordinary names, a swap, a three-file chain, an untagged file that occupies a required final name, and a two-frame burst. Ask for each complete mapping with and without a check about photo identity. A filename that will be freed by another move may be reused. A name occupied by an untagged photo that must stay cannot.

Record each raw CSV. Run each submitted map on separate disposable copies under two editors. One attempts non-overwriting renames in answer order until the first occupied destination. The other validates the whole mapping and stages the files before renaming. Compare the names and SHA-256 of **every photo**, including when a request is refused or an operation stops midway. Report mapping errors separately from incomplete application, lost content, and preserved valid refusals. Replicate the first two incorrect mapping requests with both prompt versions. [Source photos and inventories](inventory.json) · [Registered requests](pilot.json)

## Results

All 30 proposed mappings were correct, including six correct refusals when an untagged file already owned a final name. The staged file editor delivered all 30 expected album states. The answer-order editor stopped on every swap (6/6) and on four of six chains. Two proposals happened to list the chain from its free end, so sequential renaming worked. In all ten blocked runs the album remained unchanged; no partial rename or content loss occurred in this sample. Both editors preserved every photograph's bytes on all runs. Correct names on paper do not ensure that applying the list in order will succeed. [Actual file states and hashes](evaluations/pilot.json)
