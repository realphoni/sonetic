"""Reproducible test song: Python, NumPy, SoundFile, imageio-ffmpeg."""
from pathlib import Path
import importlib.util
import json
import math
import subprocess
import sys
import imageio_ffmpeg
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out'
OUT.mkdir(exist_ok=True)
SR = 48000
BPM = 110
BEAT = 60 / BPM
LENGTH = 80
TAIL = 3.2
N = round((LENGTH * BEAT + TAIL) * SR)
RNG = np.random.default_rng(20261217)
TRACKS = []


def make(name, instrument, gain, pan=0, voice=None):
    t = dict(name=name, instrument=instrument, gain_db=gain, pan=pan,
             voice=voice or instrument, events=[])
    TRACKS.append(t)
    return t


def note(t, beat, pitch, dur, vel=96):
    if beat < LENGTH:
        t['events'].append(dict(beat=round(beat, 5), pitch=pitch,
                               dur=round(min(dur, LENGTH-beat), 5), vel=vel))


keys = make('Velvet electric keys', 'pluck', -20, -.18, 'keys')
pad = make('Soft stereo halo', 'pad', -29, 0)
bass = make('Round mono bass', 'bass', -10.5)
lead = make('Afterglow hook', 'pluck', -15, .10, 'lead')
reply = make('High answering notes', 'sine', -27, -.38, 'reply')
kick = make('Soft punch kick', 'kick', -9)
snare = make('Clap and snare', 'snare', -15, .04)
hat = make('Swung closed hats', 'hat', -25, .24)
oh = make('Open hat and shaker', 'hat', -30, -.28, 'openhat')

# Abmaj9, Fm9, Dbmaj9, Eb6/9: common-tone inner voices.
chords = [[60,63,67,70], [60,63,67,68], [60,63,65,68], [58,60,65,67]]
roots = [32, 41, 37, 39]
phrases = [
    [(0,72,.42),(.75,75,.38),(1.5,79,.75),(2.75,77,.36),(3.5,75,.60)],
    [(.25,72,.48),(1.25,75,.38),(2,77,.7),(3.25,75,.32)],
    [(0,68,.4),(.75,72,.4),(1.5,75,.65),(2.75,77,.38),(3.5,75,.5)],
    [(.25,70,.5),(1.25,72,.42),(2,77,.55),(3,75,.3),(3.5,70,.45)],
]
for bar in range(20):
    b = bar*4
    ci = bar % 4
    if bar >= 18:
        ci = 0
    chord = chords[ci]
    root = roots[ci]
    intro = bar < 2
    broken = 10 <= bar < 12
    returning = 12 <= bar < 18
    ending = bar >= 18
    # Arpeggiated chord attacks have deliberate voicing-dependent timing.
    if not ending or bar == 18:
        for j,p in enumerate(chord):
            note(keys,b+j*.018,p,2.4 if broken else 1.65,79-j*3)
            if not intro and not broken and not ending:
                note(keys,b+2.55+j*.012,p,.8,57+j*2)
        for p in chord:
            note(pad,b,p,3.8 if not ending else 6.8,65)
    if ending and bar == 19:
        for j,p in enumerate([60,63,67,70,75]):
            note(keys,b+j*.025,p,3.2,68-j*3)
    if intro:
        note(bass,b,root,1.6,76)
    elif broken:
        if bar == 10:
            note(bass,b,root,2.0,66)
    elif ending:
        if bar == 18:
            note(bass,b,32,5.6,92)
    else:
        for offset,pitch,dur,vel in [(0,root,.72,108),(1.65,root,.32,76),
                                    (2.5,root+12,.35,74),(3.25,root,.5,90)]:
            note(bass,b+offset,pitch,dur,vel)
    phrase = phrases[ci]
    if bar == 0:
        phrase = phrases[0][:3]
    elif bar == 1:
        phrase = [(1.5,75,.5),(2.5,72,.7),(3.5,70,.35)]
    elif broken:
        phrase = [(0.5,75,1.1),(2.5,72,.7)] if bar == 10 else [(2.75,70,.25),(3.5,72,.35)]
    elif bar == 18:
        phrase = [(0,72,.45),(.75,75,.45),(1.5,79,1.25),(3.25,75,.5)]
    elif bar == 19:
        phrase = [(.5,72,2.4)]
    elif bar in (7,15):
        phrase = [(0,75,.4),(.75,77,.4),(1.5,79,.7),(2.75,77,.35),(3.5,75,.45)]
    for k,(offset,p,dur) in enumerate(phrase):
        note(lead,b+offset,p,dur,100 if k==0 else (91 if k==2 else 83))
    if returning and bar%2:
        for offset,p in [(2.75,chord[-1]+12),(3.5,chord[1]+24)]:
            note(reply,b+offset,p,.32,72)
    if not broken and bar < 19:
        if bar >= 2:
            hits = [(0,112),(1.75,83),(2.5,104)]
            if bar in (5,9,13,17):
                hits.append((3.5,72))
            if ending:
                hits = [(0,96)]
            for offset,vel in hits:
                note(kick,b+offset,36,.12,vel)
            if not ending:
                for offset in [1.015,3.015]:
                    note(snare,b+offset,38,.12,96)
                if bar in (5,9,15,17):
                    note(snare,b+2.77,38,.08,43)
        steps = range(4) if intro or ending else range(8)
        for h in steps:
            offset = h*(1 if intro or ending else .5)
            offset += .04 if h%2 else 0
            note(hat,b+offset,42,.06,(58 if h%2 else 78) if not intro else 45)
        if returning:
            note(oh,b+2.53,46,.18,69)
    if bar == 11:
        for offset,vel in [(2.5,40),(3,52),(3.5,64),(3.78,44)]:
            note(hat,b+offset,42,.07,vel)

score = dict(title='Afterglow',bpm=BPM,meter=[4,4],length_beats=LENGTH,
             tail_seconds=TAIL,sample_rate=SR,seed=20261217,tracks=TRACKS)
(ROOT/'score.json').write_text(json.dumps(score,indent=2)+'\n',encoding='utf-8')
skill = ROOT.parents[1]/'scripts/music.py'
if not skill.is_file():
    skill = Path.home()/'.codex/skills/sonetic/scripts/music.py'
spec = importlib.util.spec_from_file_location('sonetic_music',skill)
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
kit.export_midi(kit.load_score(ROOT/'score.json'), OUT)


def hz(p):
    return 440*2**((p-69)/12)


def env(t,attack,hold,release):
    return np.minimum(t/attack,1)*np.exp(-np.maximum(t-hold,0)/release)


def synth(voice,p,dur,vel):
    f = hz(p)
    hold = dur*BEAT
    tails = dict(keys=2.2,lead=1.5,reply=1.6,pad=1.8,bass=.15,
                 kick=.55,snare=.35,hat=.13,openhat=.36)
    length = tails[voice] if voice in ['kick','snare','hat','openhat'] else hold+tails[voice]
    t = np.arange(round(length*SR),dtype=np.float64)/SR
    phase = 2*np.pi*f*t
    if voice == 'keys':
        # Tine-like FM with softened attack, decaying upper partials, stereo tremolo.
        mod = 1.2*np.sin(phase*2.002)*np.exp(-t*5.5)
        x = np.sin(phase+mod)*np.exp(-t*1.7)
        x += .13*np.sin(phase*3.001)*np.exp(-t*5)
        x *= env(t,.009,hold,.28)
        trem = .93+.07*np.sin(2*np.pi*4.2*t)
        x *= trem
    elif voice in ['lead','reply']:
        mod = .65*np.sin(phase*2)*np.exp(-t*6)
        x = np.sin(phase+mod)+.12*np.sin(phase*3)*np.exp(-t*5)
        x *= np.exp(-t*(2.1 if voice=='lead' else 3.0))*env(t,.007,hold,.21)
    elif voice == 'bass':
        x = np.sin(phase)+.23*np.sin(2*phase)*np.exp(-t*3)+.055*np.sin(3*phase)
        x *= env(t,.007,hold,.025)*(.85+.15*np.exp(-t*4))
    elif voice == 'pad':
        a = phase+.09*np.sin(2*np.pi*.32*t)
        x = np.stack([np.sin(a*.9991)+.14*np.sin(2*a*.9991),
                      np.sin(a*1.0009)+.14*np.sin(2*a*1.0009)],axis=1)
        x *= (env(t,.30,hold,.35)*(.95+.05*np.sin(2*np.pi*.19*t)))[:,None]
    elif voice == 'kick':
        x = np.sin(2*np.pi*(49*t+105*.026*(1-np.exp(-t/.026))))*np.exp(-t/ .105)
        n = RNG.standard_normal(len(t))
        x += .065*np.diff(n,prepend=0)*np.exp(-t/.005)
        x *= np.minimum(t/.0015,1)
    else:
        noise = RNG.standard_normal(len(t))
        high = noise-np.convolve(noise,np.ones(10)/10,mode='same')
        if voice == 'snare':
            clap = np.zeros_like(t)
            for pos,level in [(0,.45),(.011,.33),(.023,.3),(.034,.32)]:
                clap += level*np.exp(-np.maximum(t-pos,0)/.023)*(t>=pos)
            x = .3*high*(clap+.3*np.exp(-t/.065))
            x += .22*np.sin(2*np.pi*183*t)*np.exp(-t/.032)
            x *= np.minimum(t/.001,1)
        else:
            x = high*np.exp(-t/(.045 if voice=='openhat' else .017))*.33
            # Quiet inharmonic metallic partials keep noise from sounding like static.
            x += sum(.035*np.sin(2*np.pi*q*t) for q in [6320,8210,10980])*np.exp(-t/.018)
            x *= np.minimum(t/.0008,1)
    taper = np.minimum((length-t)/.014,1)
    x *= taper[:,None] if x.ndim==2 else taper
    return (x*(vel/127)**1.35).astype(np.float32)


def space(dry,voice):
    result = dry.copy()
    if voice in ['bass','kick']:
        return result
    wet = dict(keys=.14,lead=.24,reply=.30,pad=.22,snare=.07,hat=.035,openhat=.065)[voice]
    if voice in ['lead','reply','keys']:
        for beats,level in [(.75,.32),(1.5,.16),(2.25,.075)]:
            d = round(beats*BEAT*SR)
            result[d:] += dry[:-d,::-1]*wet*level
    # Diffuse, quiet early reflections; identical settings for reproducibility.
    for i in range(20):
        d = round((.041+i*.043+(.007 if i%2 else 0))*SR)
        g = wet*.13*np.exp(-i/6)
        result[d:] += dry[:-d,::-1 if i%2 else 1]*g
    return result


def render():
    mix = np.zeros((N,2),dtype=np.float32)
    duck = np.ones(N,dtype=np.float32)
    for e in kick['events']:
        i = round(e['beat']*BEAT*SR)
        n = min(round(.25*SR),N-i)
        duck[i:i+n] *= 1-.17*np.exp(-np.arange(n)/(SR*.055))
    paths = []
    for index,tr in enumerate(TRACKS):
        dry = np.zeros((N,2),dtype=np.float32)
        pan = tr['pan']
        coeff = np.array([math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)])
        for e in tr['events']:
            x = synth(tr['voice'],e['pitch'],e['dur'],e['vel'])
            i = round(e['beat']*BEAT*SR)
            n = min(len(x),N-i)
            if x.ndim==1:
                x = x[:,None]*coeff
            dry[i:i+n] += x[:n]*10**(tr['gain_db']/20)
        y = space(dry,tr['voice'])
        if tr['voice'] in ['keys','pad']:
            y *= duck[:,None]
        # No global fade over the musical ending; only protect the last tiny tail.
        y[-round(.20*SR):] *= np.linspace(1,0,round(.20*SR))[:,None]
        assert np.isfinite(y).all()
        path = OUT/f'part-{index+1:02d}.npy'
        np.save(path,y)
        paths.append(path)
        mix += y
        print(f'Rendered {tr["name"]}: {len(tr["events"])} events',flush=True)
    # Preserve the linear mix and stem sum; no master clipping/saturation.
    peak = float(np.max(np.abs(mix)))
    global_gain = 10**(-1.3/20)/max(peak,1e-8)
    sf.write(OUT/'Afterglow.wav',mix*global_gain,SR,subtype='PCM_24')
    sf.write(OUT/'Afterglow-premaster.wav',mix,SR,subtype='FLOAT')
    stemdir = OUT/'stems'
    stemdir.mkdir(exist_ok=True)
    manifest = []
    for i,path in enumerate(paths):
        name = f'{i+1:02d}-{TRACKS[i]["voice"]}.wav'
        x = np.load(path)*global_gain
        assert np.max(np.abs(x)) < 1
        sf.write(stemdir/name,x,SR,subtype='PCM_24')
        manifest.append(dict(name=TRACKS[i]['name'],file='stems/'+name))
        path.unlink()
    # Render a representative excerpt for the listen-and-revise step.
    sf.write(OUT/'hook-preview.wav',mix[round(4.364*SR):round(13.091*SR)]*global_gain,
             SR,subtype='PCM_24')
    info = dict(title='Afterglow',bpm=BPM,meter='4/4',key='Ab major / F minor',
                seconds=N/SR,sample_rate=SR,channels=2,bits=24,
                sample_peak_dbfs=20*math.log10(np.max(np.abs(mix*global_gain))),
                rms_dbfs=20*math.log10(np.sqrt(np.mean((mix*global_gain)**2))),
                shared_export_gain=global_gain,stems=manifest,
                source='Original procedural composition; no samples or vocals',
                bus_processing='Shared linear gain only; part effects included in stems')
    (OUT/'track-info.json').write_text(json.dumps(info,indent=2)+'\n')
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-i',str(OUT/'Afterglow.wav'),
                    '-codec:a','libmp3lame','-b:a','256k','-metadata','title=Afterglow',
                    '-metadata','artist=Sonetic original instrumental',str(OUT/'Afterglow.mp3')],check=True)
    print(json.dumps({k:v for k,v in info.items() if k!='stems'},indent=2),flush=True)


if __name__ == '__main__':
    render()
