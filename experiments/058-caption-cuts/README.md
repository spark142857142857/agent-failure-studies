# 058 · Retiming captions after cutting footage

English · [한국어](README.ko.md)

A caption can straddle an edit, disappear entirely or need both endpoints shifted because an earlier scene was shortened. Four original six-cue timing sheets paired an interior cut with the same cut plus a later removal. The second removal shortened cue C4 and removed all of C5.

All eight delivered CSV files matched the expected edited timeline, including cue identities and millisecond endpoints. As an independent check, the verifier enumerates each surviving original millisecond, renumbers it on the final timeline, and reconstructs the interval where each caption is visible. The registered error repeat did not trigger. The task supplied the original timecodes and covered cuts in chronological order. [Requests and expected cues](pilot.json) · [Eight deliveries](runs/pilot) · [Independent frame check](verify_keys.py)
