import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import review

HAVE_AUDIO = importlib.util.find_spec('numpy') and importlib.util.find_spec('soundfile')
if HAVE_AUDIO:
    import numpy as np
    import soundfile as sf
    import produce


@unittest.skipUnless(HAVE_AUDIO,'Optional production dependencies are not installed')
class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='.test-',dir=ROOT)
        self.root = Path(self.temp.name)
        self.score = dict(bpm=120,length_beats=2,sample_rate=16000,tail_seconds=1.5,seed=8,
                          tracks=[dict(name='Keys',instrument='pluck',voice='keys',gain_db=-12,
                                       events=[dict(beat=0,pitch=60,dur=.5,vel=96)]),
                                  dict(name='Low',instrument='bass',gain_db=-12,
                                       events=[dict(beat=0,pitch=36,dur=1,vel=96)])])

    def tearDown(self):
        self.temp.cleanup()

    def render(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return produce.render(self.score,self.root/'score.json',self.root/'out',True)

    def complete_test_record(self,path):
        # Synthetic fixture tests schema/status only; never used as actual listening evidence.
        record = review.template(path)
        record.update(reviewer='TEST FIXTURE - not a listening review',source='human',
                      coverage=['full_track','transitions','ending'])
        for item in record['criteria'].values():
            item.update(status='pass',note='Synthetic validation fixture only')
        return record

    def test_synth_render_stem_sum_and_no_auto_approval(self):
        report = self.render()
        self.assertEqual(report['status'],'unreviewed_preview')
        path = self.root/'out/produced.wav'
        mix,rate = sf.read(path)
        total = np.zeros_like(mix)
        for track in report['tracks']:
            stem,sr = sf.read(self.root/'out'/track['file'])
            self.assertEqual(stem.shape,mix.shape)
            self.assertEqual(sr,rate)
            total += stem
        self.assertLess(np.max(np.abs(mix-total)),3/8388608)
        self.assertLess(np.max(np.abs(mix)),1)
        self.assertEqual(review.assess(path)['status'],'unreviewed_preview')

    def test_sample_selection_missing_regions_and_duration(self):
        rate = 16000
        t = np.arange(rate)/rate
        source = .3*np.sin(2*np.pi*261.6256*t)*np.exp(-t*3)
        sf.write(self.root/'key.wav',source,rate)
        track = self.score['tracks'][0]
        track['sample_regions'] = [dict(file='key.wav',root_pitch=60,pitch_range=[59,62])]
        report = self.render()
        self.assertEqual(report['tracks'][0]['source'],'sample_regions')
        self.assertEqual(report['seconds'],2.5)
        # Extreme one-shot transposition must never allocate past the render window.
        stretched = produce.sample_note(source[:,None],rate,127,0,.2,.1,rate,True,max_frames=800)
        self.assertEqual(len(stretched),800)
        self.assertTrue(np.isfinite(stretched).all())
        track['events'][0]['pitch'] = 72
        with self.assertRaisesRegex(ValueError,'No sample region'):
            self.render()
        track['sample_regions'][0]['file'] = 'missing.wav'
        with self.assertRaises((OSError,RuntimeError)):
            self.render()

    def test_hash_binding_and_revision_status(self):
        self.render()
        path = self.root/'out/produced.wav'
        record = self.complete_test_record(path)
        self.assertEqual(review.assess(path,record)['status'],'reviewed_production')
        record['criteria']['tone']['status'] = 'revise'
        self.assertEqual(review.assess(path,record)['status'],'needs_revision')
        record['criteria']['tone']['status'] = 'pass'
        record['audio_sha256'] = 'wrong render'
        self.assertEqual(review.assess(path,record)['status'],'unreviewed_preview')
        record['audio_sha256'] = review.sha256(path)
        self.assertEqual(review.assess(path,record,sketch=True)['status'],'sketch')

    def test_silent_export_cannot_pass(self):
        path = self.root/'silence.wav'
        sf.write(path,np.zeros((800,2)),16000,subtype='PCM_24')
        self.assertEqual(review.assess(path,self.complete_test_record(path))['status'],'needs_revision')


if __name__ == '__main__':
    unittest.main()
