# Sonetic

Music production skill for Codex: compose, arrange, produce, mix, and deliver original audio with editable project material.

**Beta 0.1.0-beta.1.** This first beta includes a production workflow, musical direction references, and a dependency-free Python sketch kit. Its basic oscillator renderer is for composition previews; it is not a Suno-style music model and does not synthesize realistic singing.

## Install

Download and extract [the beta skill ZIP](dist/sonetic-0.1.0-beta.1.zip) into your Codex skills directory. The extracted structure should be `~/.codex/skills/sonetic/SKILL.md` (Windows: `%USERPROFILE%\.codex\skills\sonetic\SKILL.md`). Use your configured `$CODEX_HOME/skills` instead if applicable. Keep a copy of an existing installation before replacing it. Start a new Codex chat to discover the skill.

Alternatively clone this repository as the `sonetic` folder inside that skills directory. The repository root is the skill entrypoint.

```text
$sonetic make a short original track with warm keys, a memorable hook, and a developed ending
```

## Try the kit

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

## Next direction

The next version will make convincing produced audio its main acceptance criterion: suitable sound sources, expressive performance, smooth transitions, coherent space, and an actual listening review. The basic MIDI/oscillator path will remain available for sketches, with its limitations explicit. A workflow skill can direct production and use available audio engines; it cannot promise the capabilities of an unconnected music model.

## License

MIT. The included composition and synthesized demo are original project material; no third-party sample library is bundled.
