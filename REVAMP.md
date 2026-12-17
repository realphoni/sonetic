# 0.2 development: produced audio first

The 0.1 beta remains available on `beta/0.1.0-beta.1` and in its versioned ZIP. This development version changes the primary acceptance criterion from successful note rendering to convincing, smooth, musically satisfying audio.

Implemented in this revision:

- Audio-source selection and a representative sounding phrase before expanding an arrangement.
- Explicit distinction between a MIDI/oscillator sketch, an unreviewed audio preview, and a listening-reviewed production.
- Optional local production renderer with shaped synth voices, sample-region instruments, stereo effects, 24-bit exports, and aligned stems.
- Listening-review records tied to the exact audio file hash; technical checks alone cannot approve a finished song.
- Connected music-generation guidance that discovers real tools without pretending Sonetic contains a generative model.

The local engine is a production starting point, not Suno-equivalent technology. No generative service is configured, no acoustic sample library is bundled, and automated tests do not certify musical quality. Further work needs representative listening tests across electronic, acoustic, and vocal briefs with suitable audio backends.
