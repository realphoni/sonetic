# Included recorded palette

The install includes 140 selected recordings from four CC0 source libraries, mapped into 11 presets. No network request or plugin activation is needed during rendering. The samples are losslessly stored as FLAC; each file decodes to exactly the selected source PCM, preserving bit depth, sample rate, transients, levels, noise, and complete tails. This is a compact starting palette, not the complete upstream libraries or their SFZ engines.

```text
python <skill>/scripts/sample_library.py list
python <skill>/scripts/sample_library.py describe grand-piano
python <skill>/scripts/sample_library.py verify
python <skill>/scripts/sample_library.py credits
```

| Preset | Source / role | Sounding MIDI range or notes |
|---|---|---|
| `grand-piano` | Close-recorded Steinway B from VCSL; two velocity layers | 46–82 |
| `fm-keys` | Sampled Yamaha TX81Z FM piano from VCSL; two velocity layers | 34–74 |
| `archtop-guitar` | Acoustic microphone signal from Karoryfer Shinyguitar; two velocity layers and two alternate takes | 43–77 |
| `finger-bass` | Karoryfer Black And Blue Basses, darkblack fingered notes; two velocity layers and two alternate takes | 21–49 |
| `studio-kit` | Virtuosity close kick/snare, overhead hats, cross-stick, and shaker | 36 kick, 37 cross-stick, 38 snare, 42 closed hat, 46 open hat, 82 shaker |
| `kick`, `snare`, `closed-hat`, `open-hat`, `sidestick`, `shaker` | Individual parts of the same kit for independent mixing | Corresponding note above |

All pitch numbers refer to sounding pitch, with MIDI 60 = C4. The bass recordings sound one octave below their upstream written filename convention; this is accounted for in the bundled root-note mapping. Use the actual range, not a filename's octave label. Range errors fail rather than silently stretching a sample across the whole keyboard.

## Use in a score

The base [score schema](score-format.md) still applies: fixed BPM, quarter-note beat positions, explicit events. Add a `sample_preset` to each track. Supply `name`, `instrument`, and `events` as usual. The preset supplies appropriate voice, gain, space, release, and regions; explicit track choices override its defaults. Do not combine `sample_preset` and `sample_regions` on one track.

```json
{
  "bpm": 96,
  "length_beats": 8,
  "sample_rate": 48000,
  "tail_seconds": 3,
  "tracks": [
    {"name": "Keys", "instrument": "pluck", "sample_preset": "grand-piano",
     "events": [{"beat": 0, "pitch": 60, "dur": 2.5, "vel": 74},
                {"beat": 0.03, "pitch": 64, "dur": 2.4, "vel": 68},
                {"beat": 0.06, "pitch": 67, "dur": 2.3, "vel": 66}]},
    {"name": "Drums", "instrument": "hat", "sample_preset": "studio-kit",
     "events": [{"beat": 0, "pitch": 36, "dur": 0.1, "vel": 96},
                {"beat": 1, "pitch": 38, "dur": 0.1, "vel": 86},
                {"beat": 1.5, "pitch": 42, "dur": 0.1, "vel": 55}]}
  ]
}
```

Render with `python <skill>/scripts/produce.py score.json --stems`. The manifest resolves recordings relative to the installed skill, so a score can live in another project folder. Sample hashes and licenses can be checked fully offline with `verify`.

## Production choices

Use the grand for exposed piano harmony; FM keys for a deliberately electronic keyboard character; the archtop for plucked melodic lines; and the bass for low-end definition. Preserve idiomatic range and articulation. Alternate takes cycle per pitch/velocity group, so unrelated drum events do not lock a repeated note to one take. Snare alternates are adjacent upstream dynamic takes, not a claim that the original library labels them as round robins.

Defaults are starting faders, not a finished balance. Source layers keep their natural level differences, with event velocity scaling. `studio-kit` applies documented per-part region gains; use the individual part presets for more control. Closed hits, kick, snare, cross-stick, and shaker retain one-shot decays. Open hat is note-gated with a short release: set its note length intentionally, because the renderer has no automatic hi-hat choke group.

The basic player does not implement pedal/release sample layers, SFZ controllers, legato, sustain loops, or time stretching. Long samples do not imply infinite sustain. Do not describe the FM keys as a recorded Rhodes or the archtop as a nylon guitar. Choose another available engine if the brief needs a different character, singing, or more detailed performance controls. Having recorded sources improves available options; it does not certify the composition or mix.

## Provenance and redistribution

Original CC0 texts, creator credits, pinned source revisions, per-file upstream paths/URLs, Git blob identities, source and bundled SHA-256 hashes, and decoded PCM hashes are included in [the asset manifest](../assets/samples/library.json) and [credits](../assets/samples/CREDITS.md). Source recordings retain their CC0 dedication; the skill's code remains MIT. No proprietary TRITON sounds, native preset states, or raw vendor banks are included.

Copy the relevant source credits into a produced project's `CREDITS.md` directly from the bundled records; no fresh license search is necessary for these unchanged files. Respect separate terms for any additional material. Technical validation and publisher provenance are recorded; no listening-based approval is claimed.
