#!/usr/bin/env python3
"""Sonetic: deterministic score -> MIDI / sketch WAV; integer PCM analysis."""
import argparse
from array import array
import json
import math
from pathlib import Path
import random
import struct
import sys
import tempfile
import wave

DRUMS = {"kick": 36, "snare": 38, "hat": 42}
PROGRAMS = {"sine": 80, "triangle": 80, "bass": 38, "pluck": 10, "pad": 89}
RELEASE = {"sine": .08, "triangle": .08, "bass": .06, "pluck": .15, "pad": .45}
DRUM_LENGTH = {"kick": .5, "snare": .28, "hat": .10}


def number(value, label, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected a number")
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{label}: must be finite and between {low} and {high}")
    return value


def integer(value, label, low, high):
    number(value, label, low, high)
    if int(value) != value:
        raise ValueError(f"{label}: expected an integer")
    return int(value)


def load_score(path):
    s = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(s, dict):
        raise ValueError("score must be an object")
    number(s.get("bpm"), "bpm", 20, 300)
    number(s.get("length_beats"), "length_beats", .01, 2000)
    integer(s.get("sample_rate", 24000), "sample_rate", 8000, 48000)
    integer(s.get("seed", 7), "seed", 0, 2147483647)
    number(s.get("tail_seconds", .75), "tail_seconds", 0, 10)
    meter = s.get("meter", [4, 4])
    if not isinstance(meter, list) or len(meter) != 2:
        raise ValueError("meter must be [numerator, denominator]")
    integer(meter[0], "meter numerator", 1, 32)
    if meter[1] not in [1, 2, 4, 8, 16, 32]:
        raise ValueError("meter denominator must be a power of two from 1 to 32")
    seconds = s["length_beats"] * 60 / s["bpm"] + s.get("tail_seconds", .75)
    if seconds > 600:
        raise ValueError("render length including tail must not exceed 600 seconds")
    tracks = s.get("tracks")
    if not isinstance(tracks, list) or not 1 <= len(tracks) <= 32:
        raise ValueError("tracks must contain 1 to 32 tracks")
    pitched = 0
    count = 0
    for i, t in enumerate(tracks):
        if not isinstance(t, dict):
            raise ValueError(f"track {i}: expected object")
        inst = t.get("instrument")
        if inst not in PROGRAMS and inst not in DRUMS:
            raise ValueError(f"track {i}: unknown instrument {inst!r}")
        if not isinstance(t.get("name"), str) or not t["name"].strip():
            raise ValueError(f"track {i}: name is required")
        pitched += inst not in DRUMS
        number(t.get("gain_db", -12), "gain_db", -80, 12)
        number(t.get("pan", 0), "pan", -1, 1)
        integer(t.get("program", PROGRAMS.get(inst, 0)), "program", 0, 127)
        events = t.get("events")
        if not isinstance(events, list):
            raise ValueError(f"track {i}: events must be an array")
        count += len(events)
        for j, e in enumerate(events):
            if not isinstance(e, dict):
                raise ValueError(f"track {i} event {j}: expected object")
            number(e.get("beat"), "beat", 0, s["length_beats"])
            number(e.get("dur"), "dur", .001, s["length_beats"])
            if e["beat"] + e["dur"] > s["length_beats"] + 1e-8:
                raise ValueError(f"track {i} event {j}: note extends beyond length_beats")
            integer(e.get("pitch", DRUMS.get(inst)), "pitch", 0, 127)
            integer(e.get("vel", 96), "vel", 1, 127)
    if pitched > 15:
        raise ValueError("at most 15 pitched tracks can use unique MIDI channels")
    if count > 100000:
        raise ValueError("at most 100000 events are supported")
    return s


def init_project(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    tracks = []

    def track(name, instrument, gain, pan=0):
        t = dict(name=name, instrument=instrument, gain_db=gain, pan=pan, events=[])
        tracks.append(t)
        return t["events"]

    def note(events, beat, pitch, dur, vel):
        events.append(dict(beat=beat, pitch=pitch, dur=dur, vel=vel))

    kick = track("Pulse", "kick", -12)
    snare = track("Backbeat", "snare", -18)
    hat = track("Hat", "hat", -26, .18)
    bass = track("Foundation", "bass", -16)
    chords = track("Harmony", "pad", -24, -.25)
    lead = track("Motif", "pluck", -14, .18)
    progression = [(45, [57, 60, 64]), (41, [57, 60, 65]),
                   (48, [55, 60, 64]), (43, [55, 59, 62])]
    motif = [(0, 69, .5), (.75, 72, .25), (1.5, 76, .75), (3, 74, .5)]
    for bar in range(8):
        b = bar * 4
        root, voicing = progression[bar % 4]
        for p in voicing:
            note(chords, b, p, 3.5, 72)
        note(bass, b, root - 12, 1.4, 98)
        note(bass, b + 2.5, root - 12, .8, 82)
        for offset, p, dur in motif:
            # The second phrase answers lower, final bar resolves.
            p += -5 if bar % 2 else 0
            if bar == 7:
                p = 69 if offset >= 1.5 else p
            note(lead, b + offset, p, dur, 100 if offset == 0 else 82)
        if bar >= 2:
            for offset in [0, 2, 2.75] if bar >= 4 else [0, 2]:
                note(kick, b + offset, 36, .12, 108 if offset == 0 else 88)
            for offset in [1, 3]:
                note(snare, b + offset, 38, .12, 92)
            for h in range(8):
                note(hat, b + h * .5 + (.035 if h % 2 else 0), 42, .08,
                     70 if h % 2 == 0 else 46)
    score = dict(title="Wiring example - replace the music", bpm=100, meter=[4, 4],
                 length_beats=32, sample_rate=24000, tail_seconds=.75, seed=7,
                 tracks=tracks)
    path = folder / "score.json"
    with path.open("x", encoding="utf-8") as f:
        json.dump(score, f, indent=2)
        f.write("\n")
    print(path.resolve())


def vlq(n):
    result = [n & 127]
    while (n := n >> 7):
        result.insert(0, (n & 127) | 128)
    return bytes(result)


def midi_track(events, end_tick):
    data = bytearray()
    previous = 0
    for tick, priority, message in sorted(events, key=lambda x: (x[0], x[1])):
        data.extend(vlq(tick - previous))
        data.extend(message)
        previous = tick
    data.extend(vlq(max(end_tick - previous, 0)) + b"\xff\x2f\x00")
    return b"MTrk" + struct.pack(">I", len(data)) + data


def export_midi(score, out):
    ppq = 960
    end = round(score["length_beats"] * ppq)
    meter = score.get("meter", [4, 4])
    tempo = round(60000000 / score["bpm"])
    conductor = [(0, 0, b"\xff\x51\x03" + tempo.to_bytes(3, "big")),
                 (0, 0, b"\xff\x58\x04" + bytes([int(meter[0]),
                  int(math.log2(meter[1])), 24, 8]))]
    chunks = [midi_track(conductor, end)]
    channels = iter(c for c in range(16) if c != 9)
    for t in score["tracks"]:
        inst = t["instrument"]
        ch = 9 if inst in DRUMS else next(channels)
        name = t["name"].encode("utf-8")
        events = [(0, 0, b"\xff\x03" + vlq(len(name)) + name)]
        if inst not in DRUMS:
            events += [(0, 0, bytes([0xC0 | ch, int(t.get("program", PROGRAMS[inst]))])),
                       (0, 0, bytes([0xB0 | ch, 10, round((t.get("pan", 0) + 1) * 63.5)])),
                       (0, 0, bytes([0xB0 | ch, 7, min(127, round(
                           127 * 10 ** (t.get("gain_db", -12) / 20)))]))]
        for e in t["events"]:
            pitch = int(e.get("pitch", DRUMS.get(inst, 60)))
            on = round(e["beat"] * ppq)
            off = max(on + 1, round((e["beat"] + e["dur"]) * ppq))
            events += [(on, 2, bytes([0x90 | ch, pitch, int(e.get("vel", 96))])),
                       (off, 1, bytes([0x80 | ch, pitch, 0]))]
        chunks.append(midi_track(events, end))
    out.mkdir(parents=True, exist_ok=True)
    path = out / "score.mid"
    path.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 1, len(chunks), ppq) + b"".join(chunks))
    print(path.resolve())


def synth_track(t, score, frames, index):
    rate = int(score.get("sample_rate", 24000))
    seconds_per_beat = 60 / score["bpm"]
    output = array("f", [0]) * (frames * 2)
    inst = t["instrument"]
    gain = 10 ** (t.get("gain_db", -12) / 20)
    angle = (t.get("pan", 0) + 1) * math.pi / 4
    left, right = gain * math.cos(angle), gain * math.sin(angle)
    for j, e in enumerate(t["events"]):
        rng = random.Random(int(score.get("seed", 7)) + index * 1000003 + j * 101)
        start = round(e["beat"] * seconds_per_beat * rate)
        hold = e["dur"] * seconds_per_beat
        release = RELEASE.get(inst, 0)
        duration = DRUM_LENGTH.get(inst, hold + release)
        count = min(round(duration * rate), frames - start)
        freq = 440 * 2 ** ((e.get("pitch", DRUMS.get(inst, 60)) - 69) / 12)
        velocity = (e.get("vel", 96) / 127) ** 1.5
        phase = 2 * math.pi * freq
        attack = .06 if inst == "pad" else .004
        previous_noise = 0
        harmonics = [h for h in [1, 2, 3, 4, 5] if h * freq < rate * .45]
        for k in range(count):
            time = k / rate
            if inst == "kick":
                x = math.sin(2 * math.pi * (48 * time + 110 * .025 *
                             (1 - math.exp(-time / .025)))) * math.exp(-time / .105)
                x *= min(1, time / .001)
            elif inst in ("snare", "hat"):
                noise = rng.uniform(-1, 1)
                high = (noise - previous_noise) * .5
                previous_noise = noise
                if inst == "snare":
                    x = (.7 * high + .3 * math.sin(2 * math.pi * 180 * time))
                    x *= math.exp(-time / .055) * min(1, time / .001)
                else:
                    x = high * math.exp(-time / .018) * min(1, time / .0005)
            else:
                env = min(1, time / attack) * max(0, 1 - max(0, time - hold) / release)
                if inst == "pluck":
                    x = sum(math.sin(phase * h * time) / (h * h) for h in harmonics)
                    x *= math.exp(-time / .30)
                elif inst == "triangle":
                    x = sum((-1) ** ((h - 1) // 2) * math.sin(phase * h * time) /
                            (h * h) for h in [1, 3, 5, 7, 9] if h * freq < rate * .45)
                    x *= .8
                elif inst == "bass":
                    x = math.sin(phase * time)
                    if 2 * freq < rate * .45:
                        x += .18 * math.sin(phase * 2 * time)
                    x *= .85
                elif inst == "pad":
                    x = (.65 * math.sin(phase * time) +
                         .35 * math.sin(phase * 1.002 * time))
                    x *= .85 + .15 * math.sin(2 * math.pi * .21 * time)
                else:
                    x = math.sin(phase * time) if freq < rate * .45 else 0
                x *= env
            # Short terminal taper also prevents hard cuts on synthesized drums.
            x *= velocity * min(1, (count - 1 - k) / max(1, round(.003 * rate)))
            output[(start + k) * 2] += x * left
            output[(start + k) * 2 + 1] += x * right
    return output


def write_wav(path, data, rate, gain):
    with wave.open(str(path), "wb") as w:
        w.setparams((2, 2, rate, 0, "NONE", "not compressed"))
        for offset in range(0, len(data), 65536):
            pcm = array("h", (max(-32768, min(32767, round(x * gain * 32767)))
                              for x in data[offset:offset + 65536]))
            if sys.byteorder != "little":
                pcm.byteswap()
            w.writeframesraw(pcm.tobytes())


def render(score, out, stems):
    rate = int(score.get("sample_rate", 24000))
    seconds = score["length_beats"] * 60 / score["bpm"] + score.get("tail_seconds", .75)
    frames = round(seconds * rate)
    mix = array("f", [0]) * (frames * 2)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".sonetic-", dir=out) as temp:
        manifest = []
        track_peak = 0
        for i, t in enumerate(score["tracks"]):
            data = synth_track(t, score, frames, i)
            track_peak = max(track_peak, max((abs(x) for x in data), default=0))
            for k, x in enumerate(data):
                mix[k] += x
            if stems:
                with (Path(temp) / str(i)).open("wb") as f:
                    data.tofile(f)
            manifest.append(dict(index=i + 1, name=t["name"],
                                 file=f"stem-{i + 1:02d}.wav" if stems else None))
        peak = max(track_peak, max((abs(x) for x in mix), default=0))
        # Attenuate only when necessary; all exports use the identical scalar.
        gain = min(1, 10 ** (-1 / 20) / peak) if peak else 1
        write_wav(out / "mix.wav", mix, rate, gain)
        del data
        if stems:
            for i, _ in enumerate(score["tracks"]):
                data = array("f")
                with (Path(temp) / str(i)).open("rb") as f:
                    data.fromfile(f, frames * 2)
                write_wav(out / f"stem-{i + 1:02d}.wav", data, rate, gain)
        report = dict(kind="basic synthesized preview, not a mastered recording",
                      seconds=frames / rate, sample_rate=rate, bits=16, channels=2,
                      shared_export_gain=gain, tracks=manifest,
                      stems_sum="within independent 16-bit quantization tolerance",
                      tail_seconds=score.get("tail_seconds", .75))
        (out / "render.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print((out / "mix.wav").resolve())


def db(value):
    return round(20 * math.log10(value), 3) if value > 0 else None


def analyze(path):
    with wave.open(str(path), "rb") as w:
        channels, width, rate, frames, compression, _ = w.getparams()
        if compression != "NONE" or width not in (1, 2, 3, 4):
            raise ValueError("analyze requires uncompressed 8/16/24/32-bit integer PCM WAV")
        sums, squares, peaks, clips = ([0.0] * channels for _ in range(4))
        cross = 0.0
        edge_peak = 0.0
        position = 0
        scale = 2 ** (width * 8 - 1)
        while raw := w.readframes(8192):
            samples = [((raw[i] - 128) if width == 1 else
                        int.from_bytes(raw[i:i + width], "little", signed=True)) / scale
                       for i in range(0, len(raw), width)]
            for offset in range(0, len(samples), channels):
                frame = samples[offset:offset + channels]
                for c, x in enumerate(frame):
                    sums[c] += x
                    squares[c] += x * x
                    peaks[c] = max(peaks[c], abs(x))
                    clips[c] += x <= -1 or x >= (scale - 1) / scale
                    if position < rate * .01 or position >= frames - rate * .01:
                        edge_peak = max(edge_peak, abs(x))
                if channels == 2:
                    cross += frame[0] * frame[1]
                position += 1
        correlation = None
        if frames and channels == 2:
            covariance = cross - sums[0] * sums[1] / frames
            variance = [max(0, squares[c] - sums[c] ** 2 / frames) for c in range(2)]
            denominator = math.sqrt(variance[0] * variance[1])
            if denominator:
                correlation = round(max(-1, min(1, covariance / denominator)), 5)
        result = dict(file=str(Path(path).resolve()), seconds=frames / rate,
                      sample_rate=rate, channels=channels, bits=width * 8,
                      sample_peak_dbfs=[db(x) for x in peaks],
                      rms_dbfs=[db(math.sqrt(x / frames)) if frames else None for x in squares],
                      dc=[round(x / frames, 7) if frames else 0 for x in sums],
                      samples_at_pcm_rails=[int(x) for x in clips],
                      first_last_10ms_peak_dbfs=db(edge_peak), stereo_correlation=correlation,
                      note="null dB means silence; no LUFS, true-peak, or listening assessment")
        print(json.dumps(result, indent=2, allow_nan=False))
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init", help="create an editable eight-bar wiring example")
    p.add_argument("folder")
    for name in ("midi", "render"):
        p = sub.add_parser(name)
        p.add_argument("score")
        p.add_argument("--out", help="output directory (default: score directory/out)")
        if name == "render":
            p.add_argument("--stems", action="store_true")
    p = sub.add_parser("analyze")
    p.add_argument("wav")
    args = parser.parse_args()
    try:
        if args.command == "init":
            init_project(args.folder)
        elif args.command == "analyze":
            analyze(args.wav)
        else:
            s = load_score(args.score)
            out = Path(args.out) if args.out else Path(args.score).resolve().parent / "out"
            if args.command == "midi":
                export_midi(s, out)
            else:
                render(s, out, args.stems)
    except (ValueError, KeyError, TypeError, OSError, wave.Error, OverflowError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
