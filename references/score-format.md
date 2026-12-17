# Score format and commands

Requires Python 3.10+ and no third-party packages. Commands resolve output relative to the score, not the current working directory. Quotes around paths are necessary when they contain spaces.

```text
python <skill>/scripts/music.py init <project>
python <skill>/scripts/music.py midi <project>/score.json
python <skill>/scripts/music.py render <project>/score.json --stems
python <skill>/scripts/music.py analyze <project>/out/mix.wav
```

`midi` and `render` accept `--out <directory>`. Render replaces `mix.wav`, `render.json`, and numbered stem files when requested. An output directory should belong to one score/version. Old surplus stems are not deleted when the track count shrinks; use a fresh version directory or read the current manifest. Analyze prints JSON and does not change the file.

## Schema

```json
{
  "title": "Original sketch",
  "bpm": 104,
  "meter": [4, 4],
  "length_beats": 8,
  "sample_rate": 24000,
  "tail_seconds": 0.75,
  "seed": 7,
  "tracks": [
    {
      "name": "Foreground",
      "instrument": "pluck",
      "gain_db": -14,
      "pan": 0.15,
      "program": 10,
      "events": [
        {"beat": 0, "pitch": 69, "dur": 0.5, "vel": 102},
        {"beat": 0.75, "pitch": 72, "dur": 0.25, "vel": 80},
        {"beat": 1.5, "pitch": 76, "dur": 1, "vel": 88}
      ]
    }
  ]
}
```

- All beat values use quarter notes, starting at **zero**, even in other meters. A 6/8 bar is 3 quarter-note beats. Seconds = beat × 60 / BPM. Length is the musical boundary, not the last event; tail is additional render time.
- Required top-level fields: `bpm`, `length_beats`, `tracks`. Tempo is fixed. Defaults: meter 4/4, sample rate 24000, tail .75 seconds, seed 7. Maximum total duration is 600 seconds; rate 8000–48000; up to 32 tracks, 15 pitched tracks, and 100000 total events. Long standard-library renders may be slow.
- Required track fields: `name`, `instrument`, `events`. `gain_db` defaults to -12, range -80 to +12; `pan` defaults to 0, range -1 left to +1 right. Numbered stem filenames avoid using user-controlled names as file paths.
- Pitched instruments: `sine`, `triangle`, `bass`, `pluck`, `pad`. Basic oscillator tones, not acoustic models. `program` is an optional zero-based General MIDI program and affects MIDI only. MIDI import timbres will differ from WAV synthesis.
- Percussion instruments: `kick`, `snare`, `hat`. One drum type per track. MIDI defaults are 36, 38, 42; an explicit `pitch` changes exported MIDI mapping but does not change the WAV drum model. Drum track pan and gain affect WAV; independent drum channel controls are omitted from MIDI because all drums share channel 10.
- Required event fields: `beat` and positive `dur`, plus `pitch` for pitched instruments. Pitch is integer MIDI 0–127, with 69 = A4. Velocity is integer 1–127, default 96. Chords are simultaneous events; rests are gaps. Events may overlap, but each event's beat + duration must fit within length.
- Pitched WAV notes release after `dur` (pad .45 seconds, pluck .15, other voices .06–.08). Synthesized drums use their own short decay, independent of event duration; MIDI uses the supplied duration. Render tail must accommodate the last audible release. High MIDI pitches above the sample rate's usable range are unsuitable for these oscillators; raise the rate or choose a lower register.
- Stereo WAV output is 16-bit integer PCM. Pan uses equal-power coefficients. Tracks mix before a shared attenuation, applied only if mix or any individual track sample peak exceeds -1 dBFS. Checking individual tracks prevents clipping in stems when parts cancel in the mix. There is no limiter, loudness normalization, dither, reverb, or true-peak control. This is a preview path.
- `render.json` maps names to numbered files and records the shared gain. Stems retain identical start, duration, and sample rate and sum to the mix within independent 16-bit quantization tolerance. MIDI channel gain approximates WAV balance rather than reproducing it exactly.

Unknown JSON fields are ignored so section/production notes may live alongside events, but misspelled optional field names will also be ignored. Check the actual render and manifest. Write event data explicitly; an arbitrary `chords` or `sections` field does not synthesize notes automatically.
