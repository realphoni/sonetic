# Installed instruments: prove the capture path first

Use an installed instrument when its sound fits the musical brief. A good sampled instrument driven by expressive note data can provide a convincing performance; MIDI is the control format, not a sound-quality category. Neither a commercial plugin name nor an attractive preset browser proves a convincing render.

## Preflight before arranging

Inspect the actual available plugin/host interfaces and the instrument's license state. Check whether it can render the needed sounds, whether required media is present, and whether demo limitations affect saving, duration, export, or unattended use. Do not start a subscription, activate a license, export protected banks, or work around restrictions as part of ordinary local production.

Load one intended sound and render a short, recognizable phrase with note releases. Verify actual non-silent audio, the intended timing, and retention of the selected sound. Build the representative 8–16 second production passage only after this capture path works. Set a modest diagnostic budget: investigate a likely failure, then choose a supported alternative or report the specific capability gap rather than repeatedly restarting hosts and consuming desktop time.

For optional VST3 hosting, discover a supported installed host or install an appropriate dependency in the project environment when authorized. Read the host's current API documentation before using it. Pedalboard was a usable host in the Silk Hour test; no dependency on that particular host or on KORG is required by Sonetic. Never invent DAW APIs or assume a General MIDI bank map controls a vendor instrument.

## Preserve the selected sound

The host may expose a default patch, native preset loading, a program API, MIDI bank/program messages, an editor, or some subset. Select through a supported path and verify it using a diagnostic render. Sending program changes that produce silence or unchanged audio is a failed capability probe, not proof of success.

Reset behavior is backend-specific. In Silk Hour's KORG TRITON Extreme/Pedalboard setup, rendering with the default reset restored the initial program; rendering with `reset=False` after editor selection preserved the chosen sound on subsequent editor inspection and produced the captured parts. This is a compatibility note, not a universal setting for every instrument. Check state and sound before and after the render. If preserving state, account for pending notes, controller values, effect tails, and time origins so that material from a previous take does not leak into the next.

Parameter listings can be cached or incomplete. Do not infer the selected patch solely from an old parameter-object representation. Confirm the current instrument state when possible and compare a known phrase rendered through the selected source. Exact duplicate decoded-audio fingerprints can reveal an ignored switch, but different fingerprints alone do not prove the right timbre. Listening remains necessary.

Use short lead-in time when required for setup, trim that exact offset consistently from all parts, and retain release/tail time. Do not shift one part independently to compensate for an unexplained host problem. Keep the same sample rate, time origin, and musical duration across captures.

## Editor and lifecycle

Use supported computer-use tools for actual UI input. Choose the exact current editor window; reobserve after each input or window recreation. Do not carry machine-specific screen coordinates, screenshot offsets, or window handles into a reusable recipe.

Keep production in the background where possible. If the user is actively using the desktop and focus conflicts occur, coordinate a brief editor interval once rather than repeatedly raising the window over their work. Return control promptly and do rendering/mixing offscreen. If a sandboxed host's window cannot be found, diagnose the desktop/session issue before launching duplicate hosts. Use authorized execution permissions when necessary for the normal desktop.

Use the host's documented close mechanism. In the test, a supported `show_editor(close_event)` flow worked where keyboard/title-bar close attempts did not complete the capture flow. Render from that selected state immediately afterward. A run-control file must be unique to the current run/role or consumed before reuse: a stale request must not auto-close a new editor before sound selection. Give waits a bounded stopping condition and shut down only this task's own host instances.

## Demo-mode boundaries

TRITON in the test reported demo mode with no program saving and a time limit. The final workflow captured audio without saving presets/programs or extracting sample banks. Record this limitation early instead of discovering it after designing a preset-save pipeline. Do not export raw state to evade a no-save restriction or restart a host for the purpose of bypassing a trial time limit.

Preserve original note/performance data and rendered parts where allowed. Record the actual instrument/patch names and required environment. A project that depends on an unavailable instrument is not fully portable. Do not infer commercial rights from successful rendering or redistribute vendor instruments, raw samples, credentials, or account data with the skill.

## Diagnose the resulting audio

```text
python <skill>/scripts/probe_source.py recordings/keys.wav recordings/lead.wav --out source-check.json --require-signal
```

Requires the production NumPy/SoundFile dependencies. Reads integer or float audio supported by SoundFile. Reports signal presence, per-channel levels, DC, stereo/mono behavior, boundary level, and decoded-audio fingerprints. `--expect-different` makes exact duplicate decoded sources fail a deliberate patch-comparison check. Without that option, duplicates are informational: identical audio can be intentional. The tool does not hear the file or approve music quality.

Silk Hour's raw preset outputs had very different levels: the guitar part was around -42 dBFS RMS while the drum part was around -21 dBFS RMS. Those values justified checking and adjusting the starting balance; they are not targets for another song. Appropriate source dynamics and faders were applied before stereo bus processing. Pre-mix captures were kept distinct from the premaster and master.

## Evidence from this test

The test established that this installed source/host could capture separate sampled-instrument parts and export a technically valid 43-second mix. It did not establish that the music sounded good, improved on another render, or matched Suno. There was no listening-capable input, so it remained an unreviewed production preview. Keep that distinction when applying these lessons.
