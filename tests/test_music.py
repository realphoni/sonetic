import contextlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
import wave
from array import array

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('music', ROOT/'scripts/music.py')
music = importlib.util.module_from_spec(spec)
spec.loader.exec_module(music)


class MusicTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='.test-', dir=ROOT)
        self.root = Path(self.temp.name)
        self.score = dict(bpm=120,length_beats=2,sample_rate=8000,tail_seconds=.5,
                          tracks=[dict(name='Hook',instrument='sine',gain_db=8,pan=0,
                                       events=[dict(beat=0,pitch=69,dur=1,vel=127)]),
                                  dict(name='Beat',instrument='kick',gain_db=-12,
                                       events=[dict(beat=.5,dur=.1,vel=90)])])

    def tearDown(self):
        self.temp.cleanup()

    def quiet(self,fn,*args):
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*args)

    def read(self,path):
        with wave.open(str(path),'rb') as w:
            return w.getparams(), array('h',w.readframes(w.getnframes()))

    def test_render_stems_and_repeatability(self):
        self.quiet(music.render,self.score,self.root,True)
        first = (self.root/'mix.wav').read_bytes()
        params,mix = self.read(self.root/'mix.wav')
        a_params,a = self.read(self.root/'stem-01.wav')
        b_params,b = self.read(self.root/'stem-02.wav')
        self.assertEqual(params,a_params)
        self.assertEqual(params,b_params)
        self.assertEqual(params.nframes,12000)
        self.assertLessEqual(max(abs(x-y-z) for x,y,z in zip(mix,a,b)),2)
        self.assertLess(max(abs(x) for x in mix),32767)
        self.quiet(music.render,self.score,self.root,True)
        self.assertEqual(first,(self.root/'mix.wav').read_bytes())

    def test_midi_contains_tracks_and_tempo(self):
        self.quiet(music.export_midi,self.score,self.root)
        data = (self.root/'score.mid').read_bytes()
        self.assertEqual(data[:4],b'MThd')
        self.assertEqual(struct.unpack('>IHHH',data[4:14]),(6,1,3,960))
        self.assertIn(b'\xff\x51\x03\x07\xa1\x20',data)
        self.assertIn(bytes([0x99,36,90]),data)
        offset = 14
        for _ in range(3):
            self.assertEqual(data[offset:offset+4],b'MTrk')
            size = int.from_bytes(data[offset+4:offset+8],'big')
            self.assertTrue(data[offset+8:offset+8+size].endswith(b'\xff\x2f\x00'))
            offset += 8+size
        self.assertEqual(offset,len(data))

    def test_analyzer_known_pcm_and_silence(self):
        for width in [1,2,3,4]:
            scale = 2**(width*8-1)
            samples = [0,scale//2,-scale//2,0]
            raw = b''.join(bytes([x+128]) if width==1 else x.to_bytes(width,'little',signed=True)
                           for x in samples)
            path = self.root/f'pcm-{width}.wav'
            with wave.open(str(path),'wb') as w:
                w.setparams((1,width,8000,0,'NONE','not compressed'))
                w.writeframes(raw)
            result = self.quiet(music.analyze,path)
            self.assertEqual(result['sample_peak_dbfs'],[-6.021])
            self.assertEqual(result['rms_dbfs'],[-9.031])
            self.assertEqual(result['dc'],[0])
        with wave.open(str(self.root/'silent.wav'),'wb') as w:
            w.setparams((2,2,8000,0,'NONE','not compressed'))
            w.writeframes(bytes(80))
        result = self.quiet(music.analyze,self.root/'silent.wav')
        self.assertEqual(result['sample_peak_dbfs'],[None,None])
        self.assertIsNone(result['stereo_correlation'])

    def test_validation_and_init_preserve_existing(self):
        self.quiet(music.init_project,self.root)
        existing = (self.root/'score.json').read_bytes()
        with self.assertRaises(FileExistsError):
            self.quiet(music.init_project,self.root)
        self.assertEqual(existing,(self.root/'score.json').read_bytes())
        music.load_score(self.root/'score.json')
        self.score['tracks'][0]['events'][0]['dur'] = 999
        (self.root/'bad.json').write_text(json.dumps(self.score))
        with self.assertRaises(ValueError):
            music.load_score(self.root/'bad.json')


if __name__ == '__main__':
    unittest.main()
