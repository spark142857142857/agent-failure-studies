# 060 · What text reaches the subtitle track?

English · [한국어](README.ko.md)

A training caption asks viewers to press `<Enter>`. The file preserves those characters by encoding the angle brackets. Chromium rendered the intended words from the file inside the reply; it rejected the whole reply, whose first line opened a Markdown code block. [Original answer](runs/pilot/02-keyboard-symbols-playback/response.txt) · [Native import record](evaluations/pilot.json)

Eight short scripts each had a plain-word and a symbol-bearing middle line. A second request asked the writer to verify the displayed characters. All 32 extracted caption files loaded, had three correct cue windows and reproduced all three intended strings. None of the 32 whole replies loaded. An intentionally unescaped control and its escaped twin produced different cue text in the same Chrome build. The test reads `getCueAsHTML().textContent` and cue timestamps; it does not measure typography or viewer comprehension. [Pilot](pilot.json) · [WebVTT cue rendering rules](https://www.w3.org/TR/webvtt1/#dom-vttcue-getcueashtml)

A second batch crossed the original request with an instruction that the entire reply would be saved, including the required first line. Across three repetitions of four original inputs, the ordinary request produced 0/12 directly usable files, the verbatim-file instruction 12/12. On four fresh inputs the same comparison was 1/12 and 12/12. All 48 inner files were correct. The comparison changes both the stated destination and the formatting instruction. [Registered transfer](file-delivery.json) · [48 native imports](evaluations/file-delivery.json) · [Case with downloadable examples](../../cases/verbatim-file-import/README.md)

For local replay run `python experiments/060-player-captions/verify_keys.py`. For a fresh native import, install Playwright 1.55.0 in a separate directory and pass `--runtime DIR --browser CHROMIUM_PATH` to the same command. The saved reader version is in each evaluation file.

Chrome loaded none of 12 ordinary whole replies across four new clips. The verbatim-file reminder yielded 12/12 whole files with the intended cue times and text, including literal entity-shaped strings. [New comparison](literal-display.json) · [Saved results](evaluations/literal-display.json) · [Five-case report](../../reports/five-recipient-transfers.md)
