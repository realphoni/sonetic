# Audio first: sound like a produced song

The user's quality reference is the smooth, complete experience of songs from Suno: a convincing foreground, supporting parts that feel performed, an arrangement with direction, and a coherent mix. It is not a demand to copy an existing song or use one mandatory service. A skill directs available engines; it is not itself a trained audio model.

## Pick the source before building the song

| Need | Suitable route | Failure to avoid |
|---|---|---|
| Complete singing performance | Supported music-generation tool, singing synthesizer, or real vocal recording | A sine lead or spoken text presented as sung vocals |
| Convincing acoustic instruments | Recorded parts, appropriate multisamples, or a suitable generative performance | A few oscillators labeled as real strings or piano |
| Electronic / synth-led music | Designed synthesis or quality instrument patches with deliberate envelopes, modulation, and performance | Default tones playing rigid notes with identical articulation |
| Editability / exact timing | DAW tracks, MIDI driving suitable instruments, sampled parts, editable stems | Treating MIDI as the final sound or promising isolated stems from a stereo file |
| Texture / ambient music | Evolving synthesis, recordings, or generated texture with intentional spectral and spatial development | Static layers with extra reverb substituted for development |

Make a representative 8–16 second passage in the actual sound palette. Include the hardest production requirement: vocal when needed, exposed acoustic lead when needed, or the full groove for rhythm-led music. Identify a source that is too thin, harsh, artificial, repetitive, or poorly articulated before multiplying it across the arrangement. A composed MIDI sketch can help, but never use it to bypass this check.

Separate the technical source proof from the listening decision. First confirm that the selected patch really renders, notes arrive at the right times, and release behavior survives capture. Then judge whether that sound serves the song. If audio input is unavailable, the technical proof is still useful, but it cannot approve the sound aesthetically. Use [native-instruments.md](native-instruments.md) for installed-plugin workflows.

## Performance and smoothness

Phrase notes instead of simply triggering them. Choose note length, articulation, velocity, accents, breath, intentional overlap, and silence by instrument and musical role. Keep pitch bends, vibrato, pedal, slides, and legato idiomatic when the engine supports them. Do not add random timing drift to tight programmed music or overlap monophonic bass notes until they collide.

For sample instruments, choose appropriate register and velocity layers; modest transposition is usually more convincing than stretching one sample over a huge range. Check attacks, source noise, release cuts, and tails. A sample's permission to be heard in a song does not necessarily permit redistributing its raw file in a skill package.

For synths, design transient, body, sustain, and release together. Give foreground timbre enough detail to stand alone. Reduce unnecessary upper partials at the sound source rather than trying to master away harshness. Layer only when the new sound adds a specific role. A synth can sound deliberately synthetic and still be excellent.

## Mix a continuous space

Choose foreground distance and shared room/ambience. Keep dry definition around words, melodic attacks, and rhythm. Give bass a stable foundation and a chosen relationship to kick. Delay should answer the phrase; prevent echoes colliding with the next focal line. Check mono before relying on stereo width.

Edit boundaries with suitable short fades or crossfades to avoid unintended clicks, while preserving intentional transients. Carry releases through section transitions. Choose a musical ending rather than cutting every source at the timeline boundary. A quiet final tail and a good LUFS reading do not prove that the body of the song works.

## Decide using the actual render

At matched playback loudness ask: Would this sound like a purposeful production without the explanation? Can the listener follow the foreground? Do the parts breathe and support each other? Does the return deliver a change worth hearing? Is anything toy-like or robotic contrary to the intended palette?

Fix source and performance problems before cosmetic bus processing. Compare changes in context. Keep an unmastered version and export notes. Follow the listening review; do not certify quality from a spectrogram or a clipping test.
