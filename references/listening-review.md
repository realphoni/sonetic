# Listening review

Review the actual final audio at a sensible, matched playback level. Listen to the whole track and revisit the defining phrase, every transition, and ending; for loops, repeat the seam. Use real audio input, a listening-capable tool, or a user's specific listening feedback. A player being displayed does not mean the agent heard it.

Record a concise observation and location for each relevant criterion:

| Criterion | Listen for |
|---|---|
| tone | Convincing sources for the intended style; foreground has character; no unintended thin, toy-like, harsh, or metallic sound |
| groove | A clear pulse or deliberate free-time behavior; drums and bass work together; timing and accents feel intentional |
| phrasing | Attacks, lengths, overlaps, breaths, and dynamics serve musical lines rather than a mechanical note grid |
| hierarchy | The hook or vocal remains legible; accompaniment and responses leave space |
| cohesion | Timbres, stereo image, depth, and ambience feel like the same production |
| development | Repetition supports identity, contrast has purpose, and the strongest section earns its place |
| transitions | Musical connection and tails survive boundaries; no unintended clicks or abrupt resets |
| ending | Appropriate resolution, suspension, fade, or loop; releases survive without dead leftover time |

Use `pass`, `revise`, or `not_applicable`, with a reason for the last two. Avoid decorative numeric quality scores. Keep a location or time range and a specific reason in each note; a sentence such as "sounds professional" is not diagnostic.

The helper can bind a review to a file hash:

```text
python <skill>/scripts/review.py produced.wav --template LISTENING.json
# Fill LISTENING.json only from an actual listening review.
python <skill>/scripts/review.py produced.wav --review LISTENING.json --out qa.json
```

The review records who/what listened, evidence source (`human` or `audio_tool`), file SHA-256, full-track/transition/ending coverage, and criterion judgments. A new render has a new hash and needs review again. The helper validates the record, not the truth or artistic quality of a self-reported judgment. Do not fill the template with invented listening evidence to obtain approval.

Without a valid listening review, the output status is `unreviewed_preview`. Technical defects or requested revisions produce `needs_revision`. `reviewed_production` means a recorded listening review and technical checks passed, not that the tool independently proved the song sounds good. The basic `music.py` renderer remains a sketch even if its numerical checks pass.

If audio input is unavailable, finish useful production and export checks, deliver a playable preview with that limitation, and request listening feedback only when it is needed to continue. Do not abandon useful work, invent subjective impressions, or silently call the track quality-approved.
