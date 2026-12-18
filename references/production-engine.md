# Local production engine

This optional engine is a better local starting point than the basic oscillator kit: shaped electric-key/pluck voices, rounded bass, stereo pads, articulated synthetic percussion, sampled-instrument regions, coherent early reflections, rhythmic echo, and 24-bit audio. It is not a neural song generator, singing tool, realistic acoustic model, or proof of good music. Select it when its palette suits the song.

```text
python -m pip install -r <skill>/requirements.txt
python <skill>/scripts/produce.py <project>/score.json --stems
python <skill>/scripts/review.py <project>/out/produced.wav
```

Dependencies: NumPy and SoundFile for rendering; imageio-ffmpeg is used by optional examples and measurement/encoding workflows. Install into the intended environment rather than changing unrelated environments. The standard-library kit remains usable without them.

The engine uses the base [score schema](score-format.md), including fixed tempo, quarter-note beat positions, validation limits, and event durations. Its additional track fields are:

| Field | Behavior |
|---|---|
| `voice` | `keys`, `lead`, `reply`, `pad`, `bass`, `kick`, `snare`, `hat`, or `openhat`. An optional production sound selection; MIDI `instrument` and `program` remain separate. |
| `space` | Scale the role's room/echo sends from 0 to 2; default 1. Bass and kick remain dry. |
| `release_seconds` | Sample note gate release, .005–5 seconds, default .18. Synth voices have their own shaped releases. |
| `sample_regions` | Optional local audio regions replacing synthesized note sources for this track. Every event must have a matching region. |
| `sample_preset` | A ready-mapped recorded instrument from the installed [bundled palette](bundled-samples.md). Use instead of explicit `sample_regions`. Track choices override preset defaults. |

Example sampled track (replace the file with a permitted recording):

```json
{
  "name": "Recorded soft keys",
  "instrument": "pluck",
  "voice": "keys",
  "gain_db": -14,
  "space": 0.6,
  "release_seconds": 0.25,
  "sample_regions": [
    {"file": "samples/C4-soft.wav", "root_pitch": 60,
     "pitch_range": [57, 63], "velocity_range": [1, 84]},
    {"file": "samples/C4-hard.wav", "root_pitch": 60,
     "pitch_range": [57, 63], "velocity_range": [85, 127]}
  ],
  "events": [{"beat": 0, "pitch": 60, "dur": 1.2, "vel": 72}]
}
```

Paths resolve relative to the score. Sources must be nonempty mono/stereo audio, at most 120 seconds each, rate 8–192 kHz, readable by SoundFile. The optional region `one_shot: true` preserves natural duration rather than gating to the note. All matching regions alternate deterministically to support different takes. Sample files are never copied into the skill automatically.

Explicit regions may also specify `gain_db` from -80 to +12, default 0, to set source balance without changing the sample file. Alternation is counted per pitch/candidate set, so unrelated events do not force a repeated note to use the same take. The bundled presets resolve directly to installed sample files; they require no copying or searching.

Playback uses linear interpolation and changes duration with pitch; it does not time-stretch, preserve formants, or implement sample loops, pedal, or legato. Use modest pitch ranges and appropriate source notes. Choose a richer DAW/sampler for exposed acoustic realism, large transpositions, sustained loops, or expressive controllers. Listen for aliasing and unnatural envelopes; this engine's existence does not make it the right backend for every brief.

Output: `produced.wav` (24-bit), `premaster.wav` (float), `production.json`, and optional aligned `stems/part-NN.wav`. `--out` sets a version folder. `--peak-db` sets a shared sample-peak target, default -1.3 dBFS, not LUFS or true peak. Gain accounts for mix and individual track peaks to prevent stem clipping. No nonlinear master processing is applied; stems sum within PCM rounding tolerance. MIDI export is separate and does not embed samples or these effects.

Use a sufficiently long `tail_seconds` for releases and echoes. A final 20 ms taper prevents a hard boundary; `tail_warning` reports substantial signal at the boundary before that taper. A taper does not replace a musical ending. Output is always marked `unreviewed_preview` until a real listening review is recorded.
