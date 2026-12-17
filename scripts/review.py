#!/usr/bin/env python3
"""Combine PCM export checks with an explicitly recorded, hash-bound listening review."""
import argparse
import contextlib
import hashlib
import io
import json
from pathlib import Path
import wave
import music

CRITERIA = ['tone','groove','phrasing','hierarchy','cohesion','development','transitions','ending']


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        while chunk := f.read(1024*1024):
            h.update(chunk)
    return h.hexdigest()


def template(path):
    return dict(audio_sha256=sha256(path),reviewer='',source=None,
                coverage=[],criteria={c:dict(status=None,note='') for c in CRITERIA})


def assess(path,review=None,sketch=False):
    path = Path(path)
    with contextlib.redirect_stdout(io.StringIO()):
        metrics = music.analyze(path)
    digest = sha256(path)
    technical = []
    if metrics['seconds']<=0:
        technical.append('Empty audio')
    if all(p is None for p in metrics['sample_peak_dbfs']):
        technical.append('Silent audio')
    if any(metrics['samples_at_pcm_rails']):
        technical.append('PCM rail samples: inspect for unintended clipping')
    evidence_errors = []
    revisions = []
    if review is None:
        evidence_errors.append('No listening review supplied')
    elif not isinstance(review,dict):
        evidence_errors.append('Listening review must be an object')
    else:
        if review.get('audio_sha256')!=digest:
            evidence_errors.append('Listening review belongs to a different audio file')
        reviewer = review.get('reviewer')
        if not isinstance(reviewer,str) or not reviewer.strip():
            evidence_errors.append('Identify who or what actually listened')
        if review.get('source') not in ['human','audio_tool']:
            evidence_errors.append('Review source must be human or audio_tool')
        coverage = review.get('coverage')
        if not isinstance(coverage,list) or not all(c in coverage for c in ['full_track','transitions','ending']):
            evidence_errors.append('Review must cover full_track, transitions, and ending')
        judgments = review.get('criteria',{})
        if not isinstance(judgments,dict):
            judgments = {}
        for criterion in CRITERIA:
            item = judgments.get(criterion)
            if not isinstance(item,dict) or item.get('status') not in ['pass','revise','not_applicable']:
                evidence_errors.append(f'{criterion}: missing listening judgment')
                continue
            note = item.get('note')
            if not isinstance(note,str) or not note.strip():
                evidence_errors.append(f'{criterion}: listening observation/reason is required')
            if item['status']=='revise':
                revisions.append(criterion)
    if technical or revisions:
        status = 'needs_revision'
    elif sketch:
        status = 'sketch'
    elif evidence_errors:
        status = 'unreviewed_preview'
    else:
        status = 'reviewed_production'
    return dict(status=status,audio_sha256=digest,technical_checks=metrics,
                technical_issues=technical,review_issues=evidence_errors,revise=revisions,
                listening_review=review,
                limitation='Validates reported evidence and PCM checks; does not itself hear or judge music')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wav')
    parser.add_argument('--review',help='Completed listening review JSON')
    parser.add_argument('--template',help='Create a blank hash-bound review without overwriting')
    parser.add_argument('--out',help='Write assessment JSON')
    parser.add_argument('--sketch',action='store_true',help='Keep a composition sketch labeled as such')
    parser.add_argument('--require-approved',action='store_true')
    args = parser.parse_args()
    try:
        if args.template:
            with Path(args.template).open('x',encoding='utf-8') as f:
                json.dump(template(args.wav),f,indent=2)
                f.write('\n')
            print(args.template)
            return
        review = json.loads(Path(args.review).read_text(encoding='utf-8-sig')) if args.review else None
        report = assess(args.wav,review,args.sketch)
        output = json.dumps(report,indent=2,allow_nan=False)+'\n'
        if args.out:
            Path(args.out).write_text(output,encoding='utf-8')
        print(output,end='')
        if args.require_approved and report['status']!='reviewed_production':
            parser.exit(2,'Audio has not passed the production review\n')
    except (OSError,ValueError,TypeError,wave.Error,EOFError) as exc:
        parser.exit(2,f'Error: {exc}\n')


if __name__ == '__main__':
    main()
