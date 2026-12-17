#!/usr/bin/env python3
"""Inspect captured instrument audio, including float files, without judging musical quality."""
import argparse
import hashlib
import json
import math
from pathlib import Path
try:
    import numpy as np
    import soundfile as sf
except ImportError as exc:
    raise SystemExit('Install production dependencies: python -m pip install -r requirements.txt') from exc


def db(value):
    return round(20*math.log10(value),4) if value>0 else None


def inspect(path,minimum_peak_db=-80):
    if not math.isfinite(minimum_peak_db) or minimum_peak_db>0:
        raise ValueError('minimum_peak_db must be finite and at most zero')
    path=Path(path)
    with sf.SoundFile(path) as source:
        channels,rate=source.channels,source.samplerate
        peak=np.zeros(channels,dtype=np.float64)
        sums=np.zeros(channels,dtype=np.float64)
        squares=np.zeros(channels,dtype=np.float64)
        invalid=above_unity=frames=0
        cross=mono_square=0.0
        digest=hashlib.sha256(json.dumps(dict(rate=rate,channels=channels),sort_keys=True).encode())
        while True:
            data=source.read(8192,dtype='float64',always_2d=True)
            if not len(data):
                break
            digest.update(data.astype('<f8',copy=False).tobytes())
            finite=np.isfinite(data)
            invalid+=int(np.count_nonzero(~finite))
            clean=np.where(finite,data,0)
            peak=np.maximum(peak,np.max(np.abs(clean),axis=0))
            sums+=np.sum(clean,axis=0)
            squares+=np.sum(clean*clean,axis=0)
            above_unity+=int(np.count_nonzero(np.abs(clean)>1))
            if channels==2:
                cross+=float(np.sum(clean[:,0]*clean[:,1]))
                mono_square+=float(np.sum(np.mean(clean,axis=1)**2))
            frames+=len(data)
        tail_peak=0.0
        if frames:
            source.seek(max(0,frames-max(1,round(rate*.1))))
            tail=source.read(dtype='float64',always_2d=True)
            tail=np.where(np.isfinite(tail),tail,0)
            tail_peak=float(np.max(np.abs(tail)))
        correlation=mono_change=None
        if frames and channels==2:
            variance=np.maximum(0,squares-sums*sums/frames)
            denominator=float(np.sqrt(variance[0]*variance[1]))
            if denominator:
                correlation=round(float(np.clip((cross-sums[0]*sums[1]/frames)/denominator,-1,1)),6)
            stereo_energy=float(np.mean(squares))
            if stereo_energy>0:
                mono_change=db(math.sqrt(mono_square/stereo_energy))
        if invalid:
            status='invalid_samples'
        elif not frames:
            status='empty'
        elif float(np.max(peak))<=10**(minimum_peak_db/20):
            status='silent_or_below_probe_threshold'
        else:
            status='signal_detected'
        return dict(file=str(path.resolve()),signal_status=status,quality_status='not_assessed',
                    sample_rate=rate,channels=channels,frames=frames,seconds=frames/rate,
                    subtype=source.subtype,decoded_audio_sha256=digest.hexdigest(),
                    sample_peak_dbfs=[db(float(v)) for v in peak],
                    rms_dbfs=[db(math.sqrt(float(v)/frames)) if frames else None for v in squares],
                    dc_per_channel=[round(float(v)/frames,9) if frames else 0 for v in sums],
                    invalid_sample_count=invalid,samples_above_unity=above_unity,
                    stereo_correlation=correlation,mono_rms_change_db=mono_change,
                    final_100ms_peak_dbfs=db(tail_peak),minimum_peak_db=minimum_peak_db,
                    note='Signal detection is not listening approval; float headroom above unity is not proof of clipping')


def compare(paths,minimum_peak_db=-80):
    results=[inspect(p,minimum_peak_db) for p in paths]
    groups={}
    for r in results:
        groups.setdefault(r['decoded_audio_sha256'],[]).append(r['file'])
    duplicates=[files for files in groups.values() if len(files)>1]
    return dict(quality_status='not_assessed',sources=results,identical_decoded_audio=duplicates,
                note='Identical sources can be intentional; different fingerprints do not verify instrument identity or musical quality')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files',nargs='+')
    parser.add_argument('--out')
    parser.add_argument('--minimum-peak-db',type=float,default=-80)
    parser.add_argument('--require-signal',action='store_true')
    parser.add_argument('--expect-different',action='store_true',help='Fail exact decoded duplicates in a deliberate patch-comparison test')
    args=parser.parse_args()
    if args.expect_different and len(args.files)<2:
        parser.error('--expect-different needs at least two source files')
    try:
        report=compare(args.files,args.minimum_peak_db)
        output=json.dumps(report,indent=2,allow_nan=False)+'\n'
        if args.out:
            Path(args.out).write_text(output,encoding='utf-8')
        print(output,end='')
        if args.require_signal and any(r['signal_status']!='signal_detected' for r in report['sources']):
            parser.exit(2,'At least one source failed signal detection; inspect the source/host before arranging\n')
        if args.expect_different and report['identical_decoded_audio']:
            parser.exit(2,'Exact decoded audio duplicates found; verify the intended patch switch\n')
    except (OSError,ValueError,TypeError,RuntimeError,OverflowError) as exc:
        parser.exit(2,f'Error: {exc}\n')


if __name__=='__main__':
    main()
