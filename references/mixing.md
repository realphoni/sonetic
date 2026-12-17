# Mix, master, and verify

## Mix from the arrangement

Begin with faders and pan. Establish foreground, foundation, and accompaniment at a comfortable listening level. If a collision persists, try a note, octave, articulation, or timing change before stacking processors. Preserve the song during mix-only work; propose composition edits separately if needed.

Kick and bass need chosen spectral and temporal roles. Audition together and at low playback level. High-pass where removing content helps; a cutoff on every track is not a principle. Avoid phase-dependent low-end tricks that disappear in mono. Check full mix and mono after widening, not only soloed channels.

Compression should solve an audible envelope or consistency problem. Choose attack/release by performance and groove, compare at matched level, and hear reduced punch, pumping, sibilance, or sustain problems. Saturation is a color, not an automatic mastering step. Reverb/delay establish depth; control sends, tails, and masking around the focal phrase.

Automation can let a response emerge without keeping it too loud throughout. A static balance and limiter cannot solve every section's hierarchy. Check the quietest and busiest sections and transitions after changes.

## Export intent

Keep an unmastered mix when preparing a separate master. Match user or destination specifications; verify current published specifications when exact compliance matters. Do not infer one universal streaming LUFS value or crush a dynamic cue to match a dance master. Apply dither when appropriate for PCM bit-depth reduction, not repeatedly on intermediate renders.

If FFmpeg is installed, an optional measurement command is:

```text
ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null -
```

Read integrated loudness and true-peak results from actual output. This measures; it does not master. Check local help if installed options differ. The Python analyzer supports uncompressed integer PCM WAV (8/16/24/32 bit); it reports sample peak, RMS, DC, clipping count, edge level, stereo correlation, and channel average energy. It does NOT measure LUFS, intersample peaks, spectral masking, or musical quality. Decode unsupported sources into a separate PCM WAV if needed, preserving the original.

## Delivery checks

- Listen through the exported file, including the first attack, transitions, and last tail. State when listening was unavailable.
- Check duration, rate, channels, unintended silence, clipping, and edits/clicks. Metrics flag a place to investigate, not an automatic defect.
- Stems: same start, length, rate, and shared gain. State master-bus processing. Import together and verify that the sum matches the intended mix within expected export precision.
- MIDI: tempo/meter, notes and durations, track names, channels, programs, and drum mapping. Standard MIDI does not retain synth timbre or DAW effects.
- Native session: reopen if available, verify assets and plugin dependencies, and deliver a portable copy. A MIDI import is not a native-session round trip.
- Name files by version and purpose; link to playable audio. Include external credits and disclose unresolved dependencies.
