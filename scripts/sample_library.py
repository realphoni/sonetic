#!/usr/bin/env python3
"""Browse and use Sonetic's bundled, pinned CC0 sample library without network access."""
import argparse
import hashlib
import json
from pathlib import Path

LIBRARY_ROOT=Path(__file__).resolve().parents[1]/'assets/samples'


def load():
    path=LIBRARY_ROOT/'library.json'
    if not path.is_file():
        raise ValueError('Bundled sample library is missing. Install the complete Sonetic package, including assets.')
    data=json.loads(path.read_text(encoding='utf-8'))
    if data.get('library_id')!='sonetic-starter-1':
        raise ValueError('Unsupported bundled sample library')
    return data


def library_file(relative):
    root=LIBRARY_ROOT.resolve()
    path=(root/relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Bundled sample path escapes its library directory')
    if not path.is_file():
        raise ValueError('Missing bundled sample file: '+str(relative))
    return path


def resolve_presets(score):
    if not any('sample_preset' in t for t in score['tracks']):
        return score
    library=load()
    tracks=[]
    for track in score['tracks']:
        if 'sample_preset' not in track:
            tracks.append(track)
            continue
        pid=track['sample_preset']
        if not isinstance(pid,str) or pid not in library['presets']:
            raise ValueError('Unknown bundled sample_preset: '+str(pid))
        if 'sample_regions' in track:
            raise ValueError('Use sample_preset or explicit sample_regions on a track, not both')
        preset=library['presets'][pid]
        merged=dict(preset['track_defaults'],**track)
        merged['sample_regions']=[dict(r,file=str(library_file(r['file']))) for r in preset['regions']]
        tracks.append(merged)
    return dict(score,tracks=tracks)


def verify():
    data=load()
    total=0
    for record in data['files']:
        path=library_file(record['file'])
        content=path.read_bytes()
        if hashlib.sha256(content).hexdigest()!=record['sha256']:
            raise ValueError('Bundled sample checksum mismatch: '+record['file'])
        total+=len(content)
    for source in data['sources']:
        library_file(source['license_file'])
    return dict(library_id=data['library_id'],files_checked=len(data['files']),
                presets=len(data['presets']),MiB=round(total/1048576,2),checksums='passed',
                quality_status='not_assessed',network_used=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['list','describe','verify','credits'])
    parser.add_argument('preset',nargs='?')
    args=parser.parse_args()
    try:
        data=load()
        if args.command=='verify':
            result=verify()
        elif args.command=='credits':
            print(library_file('CREDITS.md').read_text(encoding='utf-8'))
            return
        elif args.command=='describe':
            if args.preset not in data['presets']:
                raise ValueError('Provide a preset ID from the list command')
            result=data['presets'][args.preset]
        else:
            result={pid:{k:p[k] for k in ['label','note_range','sample_files','velocity_layers']}
                    for pid,p in data['presets'].items()}
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as exc:
        parser.exit(2,f'Error: {exc}\n')


if __name__=='__main__':
    main()
