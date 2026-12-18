# Working modes and handoff

For a finished-song request, first choose a source/engine capable of the intended sound. See [audio-production.md](audio-production.md). A connected music engine or a DAW with suitable performances may be a better fit than either local renderer. This choice follows the musical brief, available tools, and existing authorization.

Inspect the [included recorded palette](bundled-samples.md) before searching for outside samples when it suits the brief. The renderer accepts `sample_preset` names and resolves its mapped files locally. The installed skill already contains the recordings, provenance, and license texts. Native instruments and external sources remain useful for requirements this compact palette cannot meet.

## Existing DAW or session

Use the user's installed DAW and supplied session when appropriate. Keep a versioned copy before destructive edits. Discover supported connector or scripting interfaces; do not fabricate DAW APIs, menu actions, plugin availability, or native formats. With UI control, follow its guidance and inspect actual application state.

Check session media and plugins. Missing plugins can be bypassed or replaced for a preview when that serves the request, but document changed timbres. Render/freeze from the actual source when possible. Keep user playback settings unchanged unless the task calls for changing them.

An installed VST3 instrument can be a useful local production source even when no generation service is connected. See [native-instruments.md](native-instruments.md) for capability/licensing checks, patch verification, host-state handling, UI coordination, and capture. Do not equate MIDI-driven sampled-instrument performances with the basic oscillator kit; judge the actual sound and performance.

## Code-based composition

`scripts/produce.py` is the optional local audio-production route, with shaped synth voices, sample regions, room/echo effects, and 24-bit output. See [production-engine.md](production-engine.md). It requires NumPy and SoundFile. Suitable recorded sources can improve a part's character, but sample playback does not automatically make a good arrangement or convincing performance. The output remains unreviewed until listened to.

The basic `music.py` helper has no third-party dependencies. Use it for deterministic event scheduling, MIDI interchange, basic synthesized WAV sketches, aligned stems, and PCM measurements. Its schema has fixed tempo and meter; this basic renderer does not support audio samples, vocals, tempo maps, effects chains, sustain pedal, expressive controllers, or polished acoustic emulation. Do not select it as the final sound engine for a request whose quality target it cannot meet.

Use `music.py init` in a fresh directory, edit `score.json`, then render. Initialization refuses overwriting an existing score. Events are validated before render and duration is limited to prevent accidental huge renders. Re-rendering intentionally replaces generated output files. Do not use the example as a musical template for every job.

MIDI preserves notes, velocities, tempo, meter, names, basic track pan/volume, and General MIDI programs. Its synth timbres and gain behavior are approximate and differ on import. Pitched tracks get unique channels excluding percussion channel 10 (index 9); percussion tracks share that channel. Independent drum-track pan/level is not encoded because shared channel controls would collide. More than 15 pitched tracks is rejected rather than silently colliding channels.

## Listening and finishing

Use the actual final export for review. A representative phrase tests the production source before expansion; it does not replace a full-track review later. No audio-input capability means no claimed listening approval, even when playback can be displayed to the user.

Use audio playback/understanding tools on actual rendered files. If tools cannot hear, report objective checks and let the user judge the audio; do not invent listening notes. A visual waveform is not listening. Do not increase system volume to force playback.

For compressed delivery, transcode from WAV using an available encoder and inspect the result. Keep the source WAV. Do not merely rename extensions. Export stems from the real render path with consistent timeline/gain; EQ-isolated frequency bands are not original production stems.
