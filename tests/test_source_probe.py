import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
HAVE_AUDIO=importlib.util.find_spec('numpy') and importlib.util.find_spec('soundfile')
if HAVE_AUDIO:
    import numpy as np
    import soundfile as sf
    import probe_source


@unittest.skipUnless(HAVE_AUDIO,'Optional production dependencies are not installed')
class SourceProbeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='.test-',dir=ROOT)
        self.root=Path(self.temp.name)
        self.data=np.tile([[0,0],[.5,.25],[0,0],[-.5,-.25]],(8,1))

    def tearDown(self):
        self.temp.cleanup()

    def write(self,name,data=None,subtype='FLOAT',rate=8000):
        path=self.root/name
        sf.write(path,self.data if data is None else data,rate,subtype=subtype)
        return path

    def test_float_source_levels_are_diagnostics_not_approval(self):
        path=self.write('source.wav')
        r=probe_source.inspect(path)
        self.assertEqual(r['signal_status'],'signal_detected')
        self.assertEqual(r['quality_status'],'not_assessed')
        self.assertEqual(r['sample_peak_dbfs'],[-6.0206,-12.0412])
        self.assertEqual(r['rms_dbfs'],[-9.0309,-15.0515])
        self.assertEqual(r['dc_per_channel'],[0,0])
        self.assertEqual(r['stereo_correlation'],1)

    def test_float_headroom_is_not_reported_as_proven_clipping(self):
        path=self.write('headroom.wav',np.array([[0],[1.25],[0],[-1.25]]))
        r=probe_source.inspect(path)
        self.assertEqual(r['samples_above_unity'],2)
        self.assertEqual(r['signal_status'],'signal_detected')
        self.assertEqual(r['quality_status'],'not_assessed')

    def test_silence_empty_and_invalid_sources(self):
        silent=self.write('silent.wav',np.zeros((16,2)))
        empty=self.write('empty.wav',np.zeros((0,2)))
        invalid=self.write('invalid.wav',np.array([[float('nan')],[float('inf')],[.25]]))
        self.assertEqual(probe_source.inspect(silent)['signal_status'],'silent_or_below_probe_threshold')
        self.assertEqual(probe_source.inspect(empty)['signal_status'],'empty')
        r=probe_source.inspect(invalid)
        self.assertEqual(r['signal_status'],'invalid_samples')
        self.assertEqual(r['invalid_sample_count'],2)

    def test_fingerprints_compare_decoded_audio_not_container(self):
        a=self.write('float.wav')
        b=self.write('pcm.wav',subtype='PCM_24')
        c=self.write('other-rate.wav',rate=16000)
        report=probe_source.compare([a,b,c])
        self.assertEqual(len(report['identical_decoded_audio']),1)
        self.assertEqual(len(report['identical_decoded_audio'][0]),2)
        self.assertNotEqual(report['sources'][1]['decoded_audio_sha256'],report['sources'][2]['decoded_audio_sha256'])

    def test_cli_signal_failure_is_actionable(self):
        path=self.write('silent.wav',np.zeros((16,2)))
        p=subprocess.run([sys.executable,str(ROOT/'scripts/probe_source.py'),str(path),'--require-signal'],
                         capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertIn('failed signal detection',p.stderr)
        self.assertEqual(json.loads(p.stdout)['quality_status'],'not_assessed')


if __name__=='__main__':
    unittest.main()
