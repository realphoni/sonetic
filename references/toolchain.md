# Working modes and handoff

## Existing DAW or session

Use the user's installed DAW and supplied session when appropriate. Keep a versioned copy before destructive edits. Discover supported connector or scripting interfaces; do not fabricate DAW APIs, menu actions, plugin availability, or native formats. With UI control, follow its guidance and inspect actual application state.

Check session media and plugins. Missing plugins can be bypassed or replaced for a preview when that serves the request, but document changed timbres. Render/freeze from the actual source when possible. Keep user playback settings unchanged unless the task calls for changing them.

## Code-based composition

The Python helper has no third-party dependencies. Use it for deterministic event scheduling, MIDI interchange, basic synthesized WAV previews, aligned stems, and PCM measurements. Its schema has fixed tempo and meter; it does not support audio samples, vocals, tempo maps, effects chains, sustain pedal, expressive controllers, or polished acoustic emulation. Choose a richer installed engine when these matter.

Use `music.py init` in a fresh directory, edit `score.json`, then render. Initialization refuses overwriting an existing score. Events are validated before render and duration is limited to prevent accidental huge renders. Re-rendering intentionally replaces generated output files. Do not use the example as a musical template for every job.

MIDI preserves notes, velocities, tempo, meter, names, basic track pan/volume, and General MIDI programs. Its synth timbres and gain behavior are approximate and differ on import. Pitched tracks get unique channels excluding percussion channel 10 (index 9); percussion tracks share that channel. Independent drum-track pan/level is not encoded because shared channel controls would collide. More than 15 pitched tracks is rejected rather than silently colliding channels.

## Listening and finishing

Use audio playback/understanding tools on actual rendered files. If tools cannot hear, report objective checks and let the user judge the audio; do not invent listening notes. A visual waveform is not listening. Do not increase system volume to force playback.

For compressed delivery, transcode from WAV using an available encoder and inspect the result. Keep the source WAV. Do not merely rename extensions. Export stems from the real render path with consistent timeline/gain; EQ-isolated frequency bands are not original production stems.
