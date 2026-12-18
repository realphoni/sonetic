# 0.2 development: produced audio first

The 0.1 beta remains available on `beta/0.1.0-beta.1` and in its versioned ZIP. This development version changes the primary acceptance criterion from successful note rendering to convincing, smooth, musically satisfying audio.

Implemented in this revision:

- Audio-source selection and a representative sounding phrase before expanding an arrangement.
- Explicit distinction between a MIDI/oscillator sketch, an unreviewed audio preview, and a listening-reviewed production.
- Optional local production renderer with shaped synth voices, sample-region instruments, stereo effects, 24-bit exports, and aligned stems.
- Listening-review records tied to the exact audio file hash; technical checks alone cannot approve a finished song.
- Connected music-generation guidance that discovers real tools without pretending Sonetic contains a generative model.
- Native-instrument capture guidance tested against Silk Hour: license/demo preflight, proof of selected patch, backend-specific reset behavior, bounded UI coordination, and portable source records.
- Integer/float source probing with decoded-audio fingerprint comparison, level and mono diagnostics, and explicit separation from listening approval.

The Silk Hour test captured separate TRITON sampled-instrument performances and a technically valid stereo mix. It revealed a reset/patch-retention issue, demo-mode saving limits, and large raw level differences between instruments. It did not provide a perceptual quality comparison because audio input was unavailable. The new guidance records these as observed compatibility and workflow findings rather than general rules about every plugin.

Version 0.2.0-dev.3 adds a fully offline, recorded starting palette: 140 CC0 samples, losslessly stored as FLAC, with 11 mapped presets. Sources are VCSL, Virtuosity Drums, Karoryfer Shinyguitar, and Black And Blue Basses. Original source revisions, file identities/hashes, licenses, and conversion records are included. Per-pitch alternate-take selection avoids accidental repetition caused by interleaved notes.

The local engine is a production starting point, not Suno-equivalent technology. No generative service is configured, and automated tests do not certify musical quality. Further work needs representative listening tests across electronic, acoustic, and vocal briefs with suitable audio backends.
