import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys,tempfile,unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import sample_library
HAVE_AUDIO=importlib.util.find_spec('numpy') and importlib.util.find_spec('soundfile')
if HAVE_AUDIO:
    import numpy as np
    import soundfile as sf
    import produce


class LibraryManifestTests(unittest.TestCase):
    def test_hashes_licenses_and_local_assets(self):
        result=sample_library.verify()
        self.assertEqual(result['checksums'],'passed')
        self.assertGreater(result['files_checked'],0)
        self.assertFalse(result['network_used'])
        data=sample_library.load()
        self.assertEqual(len(data['files']),len({f['file'] for f in data['files']}))
        self.assertTrue(all(f['license']=='CC0-1.0' for f in data['files']))
        self.assertTrue(all(len(f['revision'])==40 and len(f['sha256'])==64 for f in data['files']))

    def test_presets_cover_declared_ranges_and_velocities(self):
        data=sample_library.load()
        for pid,preset in data['presets'].items():
            low,high=preset['note_range']
            notes=preset.get('midi_notes',range(low,high+1))
            for pitch in notes:
                for vel in range(1,128):
                    matches=[r for r in preset['regions'] if r['pitch_range'][0]<=pitch<=r['pitch_range'][1]
                             and r['velocity_range'][0]<=vel<=r['velocity_range'][1]]
                    self.assertTrue(matches,(pid,pitch,vel))
                    for r in matches:
                        self.assertLessEqual(abs(pitch-r['root_pitch']),2)

    def test_resolution_is_portable_and_does_not_mutate_score(self):
        score=dict(tracks=[dict(name='My keys',instrument='pluck',sample_preset='grand-piano',gain_db=-17,events=[])])
        resolved=sample_library.resolve_presets(score)
        self.assertNotIn('sample_regions',score['tracks'][0])
        track=resolved['tracks'][0]
        self.assertEqual(track['name'],'My keys')
        self.assertEqual(track['gain_db'],-17)
        self.assertEqual(track['voice'],'keys')
        self.assertTrue(all(Path(r['file']).is_file() for r in track['sample_regions']))
        score['tracks'][0]['sample_regions']=[]
        with self.assertRaisesRegex(ValueError,'not both'):
            sample_library.resolve_presets(score)
        score['tracks'][0].pop('sample_regions')
        score['tracks'][0]['sample_preset']='unknown-instrument'
        with self.assertRaisesRegex(ValueError,'Unknown'):
            sample_library.resolve_presets(score)


@unittest.skipUnless(HAVE_AUDIO,'Optional production dependencies are not installed')
class LibraryPlaybackTests(unittest.TestCase):
    def test_alternates_are_independent_of_other_notes(self):
        a=[dict(path='a1'),dict(path='a2')]
        b=[dict(path='b1'),dict(path='b2')]
        counters={}
        self.assertEqual(produce.choose_region(a,60,counters)['path'],'a1')
        self.assertEqual(produce.choose_region(b,62,counters)['path'],'b1')
        self.assertEqual(produce.choose_region(a,60,counters)['path'],'a2')
        self.assertEqual(produce.choose_region(b,62,counters)['path'],'b2')
        self.assertEqual(produce.choose_region(a,60,counters)['path'],'a1')

    def test_bundled_audio_renders_outside_skill_folder(self):
        with tempfile.TemporaryDirectory(prefix='.test-',dir=ROOT) as folder:
            root=Path(folder)
            score=dict(bpm=120,length_beats=2,sample_rate=16000,tail_seconds=.6,seed=5,
                       tracks=[dict(name='Kit',instrument='hat',sample_preset='studio-kit',
                                    events=[dict(beat=0,pitch=36,dur=.1,vel=96),
                                            dict(beat=.5,pitch=42,dur=.1,vel=70),
                                            dict(beat=1,pitch=38,dur=.1,vel=92)])])
            with contextlib.redirect_stdout(io.StringIO()):
                report=produce.render(score,root/'score.json',root/'out',True)
            audio,rate=sf.read(root/'out/produced.wav')
            self.assertEqual(rate,16000)
            self.assertGreater(np.max(np.abs(audio)),.001)
            self.assertLess(np.max(np.abs(audio)),1)
            self.assertEqual(report['tracks'][0]['sample_preset'],'studio-kit')
            self.assertEqual(report['status'],'unreviewed_preview')


if __name__=='__main__':
    unittest.main()
