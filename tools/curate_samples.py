"""Rebuild the bundled library from pinned CC0 sources; never used during song rendering."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,math,urllib.parse,urllib.request
import numpy as np
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
LIB=ROOT/'assets/samples'
DEFAULTS={
 'grand-piano':dict(name='Close grand piano',instrument='pluck',voice='keys',gain_db=-12,space=.3,release_seconds=.3),
 'fm-keys':dict(name='Recorded hardware FM keys',instrument='pluck',voice='keys',gain_db=-8,space=.4,release_seconds=.2),
 'archtop-guitar':dict(name='Archtop acoustic guitar',instrument='pluck',voice='lead',gain_db=-10,space=.25,release_seconds=.2),
 'finger-bass':dict(name='Fingered five-string bass',instrument='bass',voice='bass',gain_db=-8,space=0,release_seconds=.04),
 'kick':dict(name='Close acoustic kick',instrument='kick',voice='kick',gain_db=-10,space=0,release_seconds=.03),
 'snare':dict(name='Close acoustic snare',instrument='snare',voice='snare',gain_db=-14,space=0,release_seconds=.03),
 'closed-hat':dict(name='Closed acoustic hi-hat',instrument='hat',voice='hat',gain_db=-22,space=0,release_seconds=.03),
 'open-hat':dict(name='Gated acoustic open hi-hat',instrument='hat',voice='openhat',gain_db=-24,space=0,release_seconds=.035),
 'sidestick':dict(name='Acoustic cross-stick',instrument='snare',voice='snare',gain_db=-18,space=0,release_seconds=.03),
 'shaker':dict(name='Recorded shaker',instrument='hat',voice='hat',gain_db=-24,space=0,release_seconds=.03)
}
ORIGINS={
 'sgossner/VCSL':dict(creator='Versilian Studios LLC and contributors',license_file='licenses/vcsl-CC0.txt'),
 'sfzinstruments/virtuosity_drums':dict(creator='Versilian Studios, Karoryfer Samples; drums performed by Austin McMahon',license_file='licenses/drums-CC0.txt'),
 'sfzinstruments/karoryfer.shinyguitar':dict(creator='Karoryfer Samples; performed and mapped by D. Smolken',license_file='licenses/guitar-CC0.txt'),
 'sfzinstruments/karoryfer.black-and-blue-basses':dict(creator='Karoryfer Samples',license_file='licenses/bass-CC0.txt')
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def build(cache):
    cache=Path(cache)
    cache.mkdir(parents=True,exist_ok=True)
    plan=json.loads((ROOT/'tools/sample_sources.json').read_text())['sources']

    def convert(item):
        original=cache/(item['id']+Path(item['path']).suffix)
        url='https://raw.githubusercontent.com/'+item['repo']+'/'+item['revision']+'/'+urllib.parse.quote(item['path'],safe='/')
        if not original.exists():
            req=urllib.request.Request(url,headers={'User-Agent':'Sonetic-sample-curation'})
            with urllib.request.urlopen(req,timeout=60) as response:
                data=response.read(20*1024*1024+1)
            if len(data)>20*1024*1024:
                raise ValueError('Selected source exceeds download limit')
            original.write_bytes(data)
        data=original.read_bytes()
        algorithm=hashlib.sha1 if len(item['git_blob'])==40 else hashlib.sha256
        if algorithm(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=item['git_blob']:
            raise ValueError('Upstream blob mismatch: '+item['path'])
        info=sf.info(original)
        if info.subtype not in ['PCM_16','PCM_24'] or info.channels not in [1,2]:
            raise ValueError('Expected integer mono/stereo source without bit-depth conversion')
        pcm,rate=sf.read(original,dtype='int32',always_2d=True)
        if not np.any(pcm):
            raise ValueError('Silent sample: '+item['path'])
        relative='audio/'+item['preset']+'/'+Path(item['path']).stem+'.flac'
        target=LIB/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        sf.write(target,pcm,rate,format='FLAC',subtype=info.subtype)
        decoded,out_rate=sf.read(target,dtype='int32',always_2d=True)
        if rate!=out_rate or not np.array_equal(pcm,decoded):
            raise ValueError('Lossless conversion check failed: '+relative)
        record=dict(item,file=relative,license='CC0-1.0',source_url=url,
                    source_sha256=sha256(data),sha256=sha256(target.read_bytes()),
                    decoded_pcm_sha256=sha256(pcm.astype('<i4',copy=False).tobytes()),
                    sample_rate=rate,channels=info.channels,frames=len(pcm),seconds=len(pcm)/rate,
                    subtype=info.subtype,bundled_bytes=target.stat().st_size,
                    conversion='Lossless FLAC; decoded PCM bit-identical; no trimming, normalization, or denoising')
        print(item['id'],'lossless',flush=True)
        return record

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records=list(pool.map(convert,plan))
    presets={}
    for pid,defaults in DEFAULTS.items():
        files=[f for f in records if f['preset']==pid]
        roots=sorted({f['root_pitch'] for f in files})
        pitched=len(roots)>1
        ranges={}
        for i,pitch in enumerate(roots):
            low=math.floor((roots[i-1]+pitch)/2)+1 if i else pitch-2
            high=math.floor((pitch+roots[i+1])/2) if i+1<len(roots) else pitch+2
            ranges[pitch]=[max(0,low),min(127,high)] if pitched else [pitch,pitch]
        regions=[dict(file=f['file'],root_pitch=f['root_pitch'],pitch_range=ranges[f['root_pitch']],
                      velocity_range=f['velocity_range'],one_shot=f.get('one_shot',False)) for f in files]
        presets[pid]=dict(label=defaults['name'],track_defaults=defaults,regions=regions,
                          note_range=[min(r['pitch_range'][0] for r in regions),max(r['pitch_range'][1] for r in regions)],
                          source_repositories=sorted({f['repo'] for f in files}),
                          velocity_layers=len({tuple(f['velocity_range']) for f in files}),
                          sample_files=len(files))
    kit_regions=[]
    kit_ids=['kick','snare','sidestick','closed-hat','open-hat','shaker']
    for pid in kit_ids:
        offset=DEFAULTS[pid]['gain_db']+12
        kit_regions.extend(dict(region,gain_db=offset) for region in presets[pid]['regions'])
    presets['studio-kit']=dict(label='Acoustic kit and shaker',track_defaults=dict(name='Acoustic kit',instrument='hat',voice='hat',gain_db=-12,space=0,release_seconds=.035),
                              regions=kit_regions,midi_notes=[36,37,38,42,46,82],
                              note_range=[36,82],source_repositories=['sfzinstruments/virtuosity_drums'],
                              sample_files=len(kit_regions),velocity_layers=3)
    sources=[dict(repository=repo,url='https://github.com/'+repo,license='CC0-1.0',
                  revision=next(f['revision'] for f in records if f['repo']==repo),**data)
             for repo,data in ORIGINS.items()]
    manifest=dict(library_id='sonetic-starter-1',license='CC0-1.0',presets=presets,files=records,sources=sources,
                  sample_count=len(records),total_bytes=sum(f['bundled_bytes'] for f in records),
                  root_pitch_convention='MIDI 60=C4. Bass roots describe sounding pitch, one octave below upstream written filenames.',
                  verification='Upstream Git blobs and lossless decoded PCM verified. Listening quality is not certified.')
    (LIB/'library.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    credits='# Sonetic bundled samples\n\nSelected recordings from the following CC0-1.0 libraries. Original license texts are included in `licenses/`. Code remains MIT; these recordings retain their source CC0 dedication.\n\n'
    for s in sources:
        credits+=f'- [{s["repository"]}]({s["url"]}), revision `{s["revision"]}`. {s["creator"]}. License: [{s["license"]}]({s["license_file"]}).\n'
    credits+='\nThe full per-file origin, source Git blob, upstream URL, SHA-256 hashes, audio properties, and transformations are recorded in `library.json`. All bundled FLAC files decode to exactly the selected source PCM; no tails, transients, levels, or noise were changed.\n\nThis is a compact selected subset, not the complete upstream libraries or their SFZ engines. Articulation controllers, pedal/release layers, and sample looping are not included. Selection is based on documented provenance, musical roles, pitch/velocity coverage, and technical validation; no listening approval is claimed.\n'
    (LIB/'CREDITS.md').write_text(credits,encoding='utf-8')
    print(json.dumps(dict(samples=len(records),presets=len(presets),MiB=round(manifest['total_bytes']/1048576,2)),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True,help='Cache of pinned original source files')
    build(parser.parse_args().cache)
