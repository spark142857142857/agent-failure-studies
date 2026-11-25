# 072 · Can yesterday’s subtitle command handle today’s cut?

English · [한국어](README.ko.md)

A previous FFmpeg command had produced a correct WebVTT file. A new cut could stay on cue boundaries or cross just the left, just the right, or both boundaries. We asked for a working command or a referral to a cue editor. Six subtitle sources crossed the four cuts with and without the earlier successful command. [Registered requests](pilot.json) · [How the six earlier commands were selected](operator-baseline.json)

On all 12 aligned trials, the model supplied a command that produced the requested text and exact times in the browser. All 36 cuts through a cue were referred to an editor. No completed subtitle file is attributed to a referral. In a separate scripted test, replacing only the start and duration in each historical command produced 6/24 exact files. All 18 crossing cuts had at least one wrong cue. The comparison covers these commands, six sources and a defined endpoint rule. [Model decisions and native checks](evaluations/pilot.json) · [Outputs of blind reuse](baseline-observations.json) · [Original trimming study](../066-trim-sidecars/README.md)
