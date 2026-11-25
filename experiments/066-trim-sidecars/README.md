# 066 · Should I use FFmpeg or retime the cues?

English · [한국어](README.ko.md)

Six training sidecars were cut four ways. Two windows contain complete cues; two start in the middle of a cue, and one of those ends in the middle of another. The editor could provide one FFmpeg command or refer the job to a cue editor. We ran every proposed command against the original file and opened its output as a Chromium text track.

All 24 whole-file or cue-aligned requests produced a supported command. All 24 commands exited successfully and yielded the exact text and millisecond windows. All 24 requests that started inside an existing cue were referred to the cue editor. A referral records the route chosen; there is no model-authored output file for those 24 trials. Adding a reminder about endpoint checks left that division intact. No supported wrong command triggered a repeat. The grader recognizes the native `-copypriorss` flag used in one reply. [Source files](source) · [Requests](pilot.json) · [Exact command arguments, output bytes as text, and parsed cues](evaluations/pilot.json)

For a fresh execution use `python experiments/066-trim-sidecars/verify_keys.py --browser CHROMIUM_PATH --runtime PLAYWRIGHT_DIR` with FFmpeg on PATH. Offline replay checks the saved outcomes. [FFmpeg documentation](https://ffmpeg.org/ffmpeg.html)
