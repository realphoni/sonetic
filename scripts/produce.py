#!/usr/bin/env python3
"""Render a Sonetic score with shaped synths or local sample regions and effects."""
import argparse
import json
import math
from pathlib import Path
import tempfile

try:
    import numpy as np
    import soundfile as sf
except ImportError as exc:
    raise SystemExit('Install the production dependencies: python -m pip install -r requirements.txt') from exc

import music
import voices
import sample_library

VOICE_MAP = dict(pluck='lead',pad='pad',bass='bass',sine='reply',triangle='keys',
                 kick='kick',snare='snare',hat='hat')
VOICES = {'keys','lead','reply','pad','bass','kick','snare','hat','openhat'}


def load_sources(score, score_path):
    """Validate media and region coverage before writing a render."""
    bank = {}
    regions_by_track = []
    base = Path(score_path).resolve().parent
    for track in score['tracks']:
        voice = track.get('voice',VOICE_MAP[track['instrument']])
        if voice not in VOICES:
            raise ValueError(f'Unsupported production voice: {voice}')
        music.number(track.get('space',1),'space',0,2)
        release = track.get('release_seconds',.18)
        music.number(release,'release_seconds',.005,5)
        regions = track.get('sample_regions',[])
        if not isinstance(regions,list):
            raise ValueError('sample_regions must be a list')
        prepared = []
        for region in regions:
            if not isinstance(region,dict):
                raise ValueError('Each sample region must be an object')
            file = region.get('file')
            if not isinstance(file,str) or not file:
                raise ValueError('Sample region requires file')
            path = (base/file).resolve()
            music.integer(region.get('root_pitch'),'root_pitch',0,127)
            pitch_range = region.get('pitch_range',[0,127])
            velocity_range = region.get('velocity_range',[1,127])
            for label,interval,lo,hi in [('pitch_range',pitch_range,0,127),
                                         ('velocity_range',velocity_range,1,127)]:
                if not isinstance(interval,list) or len(interval)!=2:
                    raise ValueError(f'{label} must contain two integers')
                for v in interval:
                    music.integer(v,label,lo,hi)
                if interval[0]>interval[1]:
                    raise ValueError(f'{label} must be ascending')
            if not isinstance(region.get('one_shot',False),bool):
                raise ValueError('one_shot must be boolean')
            music.number(region.get('gain_db',0),'region gain_db',-80,12)
            if path not in bank:
                info = sf.info(path)
                if info.channels not in [1,2] or info.duration<=0 or info.duration>120:
                    raise ValueError(f'Sample must be nonempty mono/stereo and <=120 seconds: {path}')
                if not 8000 <= info.samplerate <= 192000:
                    raise ValueError(f'Unsupported sample rate: {path}')
                data,rate = sf.read(path,dtype='float32',always_2d=True)
                if not np.isfinite(data).all():
                    raise ValueError(f'Sample has nonfinite values: {path}')
                bank[path] = (data,rate)
            prepared.append(dict(path=path,root_pitch=region['root_pitch'],
                                 pitch_range=pitch_range,velocity_range=velocity_range,
                                 one_shot=region.get('one_shot',False),gain_db=region.get('gain_db',0)))
        for event in track['events']:
            if regions and not matching(prepared,event,track):
                raise ValueError(f'No sample region covers an event in {track["name"]}')
        regions_by_track.append(prepared)
    return bank,regions_by_track


def matching(regions,event,track):
    p = event.get('pitch',music.DRUMS.get(track['instrument'],60))
    v = event.get('vel',96)
    return [r for r in regions if r['pitch_range'][0]<=p<=r['pitch_range'][1]
            and r['velocity_range'][0]<=v<=r['velocity_range'][1]]


def choose_region(candidates,pitch,counters):
    # Alternate per note/layer, so interleaved kick/hat events cannot pin one take.
    key=(pitch,tuple(str(r['path']) for r in candidates))
    index=counters.get(key,0)
    counters[key]=index+1
    return candidates[index%len(candidates)]


def sample_note(data,source_rate,root_pitch,pitch,hold,release,rate,one_shot=False,max_frames=None):
    """Linear interpolation, modest transposition; no sample looping or time stretching."""
    step = source_rate/rate * 2**((pitch-root_pitch)/12)
    natural_frames = max(1,int(math.ceil(len(data)/step)))
    frames = natural_frames if one_shot else min(natural_frames,round((hold+release)*rate))
    frames = min(frames,max_frames if max_frames is not None else round(rate*600))
    index = np.arange(frames,dtype=np.float64)*step
    source_index = np.arange(len(data))
    output = np.stack([np.interp(index,source_index,data[:,c],left=0,right=0)
                       for c in range(data.shape[1])],axis=1).astype(np.float32)
    time = np.arange(frames)/rate
    attack = np.minimum(time/.0015,1)
    gate = np.ones(frames) if one_shot else np.clip((hold+release-time)/release,0,1)
    terminal = np.minimum((frames-1-np.arange(frames))/max(1,round(.005*rate)),1)
    output *= (attack*gate*terminal)[:,None]
    return output


def render(score,score_path,out,stems=False,peak_db=-1.3):
    score=sample_library.resolve_presets(score)
    bank,regions = load_sources(score,score_path)
    rate = int(score.get('sample_rate',48000))
    beat = 60/score['bpm']
    tail = score.get('tail_seconds',.75)
    frames = round((score['length_beats']*beat+tail)*rate)
    music.number(peak_db,'peak_db',-24,-.1)
    voices.configure(rate,score['bpm'],int(score.get('seed',7)))
    mix = np.zeros((frames,2),dtype=np.float32)
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    manifest = []
    max_track_peak = 0
    with tempfile.TemporaryDirectory(prefix='.production-',dir=out) as folder:
        for i,track in enumerate(score['tracks']):
            dry = np.zeros_like(mix)
            voice = track.get('voice',VOICE_MAP[track['instrument']])
            pan = track.get('pan',0)
            angle = (pan+1)*math.pi/4
            coeff = np.array([math.cos(angle),math.sin(angle)],dtype=np.float32)
            region_counters={}
            for j,event in enumerate(track['events']):
                p = event.get('pitch',music.DRUMS.get(track['instrument'],60))
                v = event.get('vel',96)
                start = round(event['beat']*beat*rate)
                candidates = matching(regions[i],event,track)
                if candidates:
                    region = choose_region(candidates,p,region_counters)
                    source,sr = bank[region['path']]
                    x = sample_note(source,sr,region['root_pitch'],p,event['dur']*beat,
                                    track.get('release_seconds',.18),rate,region['one_shot'],
                                    max_frames=max(0,frames-start))
                    x *= (v/127)**1.35 * 10**(region.get('gain_db',0)/20)
                else:
                    x = voices.synth(voice,p,event['dur'],v)
                if x.ndim==1:
                    x = x[:,None]*coeff
                elif x.shape[1]==1:
                    x = x*coeff
                else:
                    # Balance an existing stereo source, without widening low end.
                    x *= coeff*math.sqrt(2)
                count = min(len(x),frames-start)
                if count>0:
                    dry[start:start+count] += x[:count]*10**(track.get('gain_db',-12)/20)
            audio = voices.space(dry,voice,track.get('space',1))
            # Tail truncation is disclosed in the manifest; taper only the last 20 ms.
            end_peak = float(np.max(np.abs(audio[-max(1,round(.02*rate)):])))
            taper = min(len(audio),max(2,round(.02*rate)))
            audio[-taper:] *= np.linspace(1,0,taper)[:,None]
            if not np.isfinite(audio).all():
                raise ValueError('Nonfinite render')
            max_track_peak = max(max_track_peak,float(np.max(np.abs(audio))))
            mix += audio
            if stems:
                np.save(Path(folder)/f'{i}.npy',audio)
            manifest.append(dict(name=track['name'],voice=voice,
                                 sample_preset=track.get('sample_preset'),
                                 source='sample_regions' if regions[i] else 'designed_synthesis',
                                 file=f'stems/part-{i+1:02d}.wav' if stems else None,
                                 tail_at_boundary_peak=end_peak))
        peak = max(max_track_peak,float(np.max(np.abs(mix))))
        gain = 10**(peak_db/20)/peak if peak else 1
        sf.write(out/'produced.wav',mix*gain,rate,subtype='PCM_24')
        sf.write(out/'premaster.wav',mix,rate,subtype='FLOAT')
        if stems:
            (out/'stems').mkdir(exist_ok=True)
            for i,entry in enumerate(manifest):
                audio = np.load(Path(folder)/f'{i}.npy')
                sf.write(out/entry['file'],audio*gain,rate,subtype='PCM_24')
        report = dict(status='unreviewed_preview',engine='sonetic-local-production',
                      seconds=frames/rate,sample_rate=rate,channels=2,bits=24,
                      shared_export_gain=gain,master_processing='Shared linear gain only',
                      stems_sum='Within independent 24-bit quantization tolerance',
                      tail_warning=any(e['tail_at_boundary_peak']>.001 for e in manifest),
                      tracks=manifest,limitations='No singing, acoustic model, sample looping, or true-peak limiter')
        (out/'production.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print((out/'produced.wav').resolve())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('score')
    parser.add_argument('--out')
    parser.add_argument('--stems',action='store_true')
    parser.add_argument('--peak-db',type=float,default=-1.3)
    args = parser.parse_args()
    try:
        score = music.load_score(args.score)
        out = Path(args.out) if args.out else Path(args.score).resolve().parent/'out'
        render(score,args.score,out,args.stems,args.peak_db)
    except (OSError,ValueError,TypeError,KeyError,RuntimeError) as exc:
        parser.exit(2,f'Error: {exc}\n')


if __name__ == '__main__':
    main()
