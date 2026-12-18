# Sonetic

Music production skill for Codex: compose, arrange, produce, mix, and deliver original audio with editable project material.

**0.2 development: produced audio first.** The main criterion is a convincing, smooth song with expressive parts, coherent production, and a listening review. MIDI supports composition and editing. A basic oscillator bounce is a sketch, not a finished production. Sonetic is a workflow and toolkit; it does not contain a Suno-style music model or synthesize realistic singing by itself.

The published [0.1 beta](https://github.com/realphoni/sonetic/tree/beta/0.1.0-beta.1) is preserved separately, with its source and example. See [the revamp status](REVAMP.md) for what has actually changed and what remains unproven.

## Install

Download the [current development source ZIP with bundled samples](https://github.com/realphoni/sonetic/archive/refs/heads/improve/bundled-samples.zip), extract it, rename its top folder to `sonetic`, and place it in your Codex skills directory. The resulting structure should be `~/.codex/skills/sonetic/SKILL.md` (Windows: `%USERPROFILE%\.codex\skills\sonetic\SKILL.md`). Keep the included `assets/` directory. Use your configured `$CODEX_HOME/skills` instead if applicable. Keep a copy of an existing installation before replacing it. Start a new Codex chat to discover the skill.

The original [0.1 beta ZIP](https://github.com/realphoni/sonetic/raw/refs/heads/beta/0.1.0-beta.1/dist/sonetic-0.1.0-beta.1.zip) remains available; it predates the included samples. The development source archive includes the complete usable skill plus repository-only documentation/tests. `python tools/package.py` builds a skill-only ZIP locally, including all samples, without committing another large copy of the audio into `dist/`.

Alternatively clone this repository as the `sonetic` folder inside that skills directory. The repository root is the skill entrypoint.

```text
$sonetic make a short original track with warm keys, a memorable hook, and a developed ending
```

## Try the kit

**Recorded samples are included.** Version 0.2.0-dev.3 bundles 140 selected recordings (about 74 MiB, lossless FLAC): grand piano, hardware FM keys, archtop guitar, fingered bass, and acoustic drums/percussion. These form 11 ready-mapped presets with velocity layers and alternate hits. No sample search, account, plugin activation, or download is required while making a track.

```sh
python scripts/sample_library.py list
python scripts/sample_library.py verify
```

Set a track's `sample_preset` to `grand-piano`, `fm-keys`, `archtop-guitar`, `finger-bass`, or `studio-kit`, or choose an individual drum preset. See [the bundled sample guide](references/bundled-samples.md) for a complete score example and instrument ranges. Files are pinned to source revisions, checked against upstream Git blobs, and losslessly converted with decoded PCM equality verified. This is technical/provenance validation, not a listening-based quality guarantee.

For local audio production, install the optional dependencies and choose suitable sounds before expanding the arrangement:

```sh
python -m pip install -r requirements.txt
python scripts/produce.py my-track/score.json --stems
python scripts/review.py my-track/out/produced.wav
```

The production engine adds shaped voices, sample-region instruments, stereo effects, 24-bit WAV, and aligned stems. Read [the production engine guide](references/production-engine.md) before configuring samples. It is an available production route, not a substitute for a suitable DAW or connected generative engine when those better match the brief. Without an actual listening review, successful exports remain labeled `unreviewed_preview`.

For installed sampled instruments, read [the native-instrument capture guide](references/native-instruments.md). It incorporates the Silk Hour test's source/licensing preflight, patch-reset compatibility finding, editor lifecycle, and level-balancing lessons. Inspect captured integer or float audio before arranging or mixing further:

```sh
python scripts/probe_source.py recordings/keys.wav recordings/lead.wav --out source-check.json --require-signal
```

The probe measures signal and export properties; it cannot judge whether a source sounds good. No KORG sounds, trial software, preset states, or raw vendor samples are bundled.

Python 3.10+; no packages required for the basic commands:

```sh
python scripts/music.py init my-track
# Replace the example composition in my-track/score.json.
python scripts/music.py midi my-track/score.json
python scripts/music.py render my-track/score.json --stems
python scripts/music.py analyze my-track/out/mix.wav
```

See [the skill](SKILL.md) and [score schema](references/score-format.md). The starter music is a wiring example, not a finished production for reuse as every user's song. A request for music should result in playable audio; MIDI supports editing and interchange.

## Beta example: Afterglow

[Listen to Afterglow](examples/afterglow/Afterglow.mp3): a 47-second original instrumental at 110 BPM. The [example directory](examples/afterglow) contains the score, arrangement, credits, reproducible NumPy production script, and export checks. This example uses a richer custom renderer than the standard-library kit. It remains a synthesized beta example, not a claim of Suno-level sound quality. Audio input was unavailable during its creation, so it has objective export checks but no completed listening review.

To reproduce it, install `numpy soundfile imageio-ffmpeg`, then run:

```sh
python examples/afterglow/produce.py
python examples/afterglow/verify.py
```

The first command writes WAV, MP3, MIDI, and aligned stems into `examples/afterglow/out/`. FFmpeg supplied by imageio-ffmpeg is used for encoding and loudness measurement.

## Development

```sh
python -m unittest discover -s tests -v
python tools/package.py
```

The packaging command produces a versioned skill ZIP and SHA-256 checksum in `dist/`. Repository-only tests, generated audio, and local caches are excluded from the installable skill.

## Production standard

Convincing produced audio is the acceptance criterion: suitable sound sources, expressive performance, smooth transitions, coherent space, and an actual listening review. The basic MIDI/oscillator path remains available for sketches. Review records bind to the exact audio file hash; technical measurements cannot supply missing listening evidence. No connected generation provider or third-party sample library is bundled.

## License

Sonetic code and documentation are MIT. Bundled recordings retain the source libraries' CC0-1.0 dedication; see [sample credits](assets/samples/CREDITS.md), original license texts, and the per-file manifest. No proprietary TRITON sounds or preset states are bundled.
