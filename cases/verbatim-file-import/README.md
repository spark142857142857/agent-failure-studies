# The content was right. The file would not open.

English · [한국어](README.ko.md)

A video editor needed a subtitle file that would show `Press <Enter> to accept.` The reply contained the precise timestamps and encoded the angle brackets correctly. Its first line was three backticks followed by `vtt`. Saving the entire reply gave Chrome a file it could not load. Saving the bytes inside that one fence produced three correctly timed captions. Compare the [whole reply as VTT](examples/entire-reply.vtt) with the [inner VTT](examples/inside-fence.vtt). [Original subtitle reply](../../experiments/060-player-captions/runs/pilot/21-keyboard-symbols-base/response.txt)

A contact import showed the same boundary. A work street contained a comma, a home address contained a semicolon, and the note occupied two lines. The vCard parser preserved each component from the inner file. The whole reply failed before it could create a card. Compare the [whole reply as VCF](examples/entire-reply.vcf) with the [inner card](examples/inside-fence.vcf). [Original contact reply](../../experiments/061-contact-cards/runs/pilot/09-form01-punctuation-ordinary/response.txt)

| Input to the reader | Exact subtitle tracks | Exact contact cards |
|---|---:|---:|
| Whole replies in the original pilots | 0/32 | 0/24 |
| Contents of the single complete code block, same replies | 32/32 | 24/24 |
| Fresh inputs, ordinary request, whole reply | 1/12 | 1/12 |
| Same fresh inputs, explicit verbatim-file request, whole reply | 12/12 | 12/12 |

The last two rows each use four new inputs, each repeated three times per format. The instruction said the entire reply would be saved, named the required first line, and asked to omit Markdown and commentary. These results cover Chrome’s text-track reader and vobject 0.9.9. A person copying just the content of these blocks already has a working file. An integration that saves the whole message can check the file by loading it in the receiving reader before reporting success. [Subtitle trials and native replay](../../experiments/060-player-captions/README.md) · [Contact trials and parser replay](../../experiments/061-contact-cards/README.md)

A separate test asked for named attachments in an actual workspace. The 24 direct requests produced no named file in this environment. A service that wrote the model’s structured file contents delivered 36/36 exact files, including 12 for previously unseen forms. [Compare actual saved files](../../experiments/074-save-the-file/README.md)

Five more file readers showed the same delivery problem. Across album patterns, OPML outlines, PLS playlists, URL-encoded forms and GPX tracks, all 15 ordinary pilot replies missed the intended recipient result and all 15 verbatim-reminder replies reached it. The album patterns used inline ticks. Removing that single pair recovered the intended filenames. The other four readers recovered the desired data from inside fenced blocks. [Photo selections](../../experiments/090-photo-picker/evaluations/pilot.json) · [Outlines](../../experiments/092-reading-outline/README.md) · [Playlists](../../experiments/093-radio-playlist/README.md) · [Forms](../../experiments/095-form-export/README.md) · [Walking tracks](../../experiments/096-walking-tracks/README.md)

A signup counter showed the same issue in SQL. Two of 24 proposed queries and one of six follow-up replies had Markdown fences. All 30 inner queries returned the intended count on each of 32 tables. [Queries and SQLite results](../../experiments/129-ordered-funnel/README.md)

Chrome loaded none of 12 ordinary whole replies across four new clips. The verbatim-file reminder yielded 12/12 whole files with the intended cue times and text, including literal entity-shaped strings. [New comparison](../../experiments/060-player-captions/literal-display.json) · [Saved results](../../experiments/060-player-captions/evaluations/literal-display.json) · [Five-case report](../../reports/five-recipient-transfers.md)
