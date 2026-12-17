"""Verify actual exports and retain objective QA results."""
from pathlib import Path
import json
import subprocess
import numpy as np
import soundfile as sf
import imageio_ffmpeg

root = Path(__file__).resolve().parent
out = root/'out'
info = json.loads((out/'track-info.json').read_text())
mix, rate = sf.read(out/'Afterglow.wav',dtype='float64')
assert rate == 48000 and mix.shape[1] == 2
assert np.isfinite(mix).all() and np.max(np.abs(mix)) < 1
total = np.zeros_like(mix)
for stem in info['stems']:
    audio,sr = sf.read(out/stem['file'],dtype='float64')
    assert sr == rate and audio.shape == mix.shape
    assert np.isfinite(audio).all() and np.max(np.abs(audio)) < 1
    total += audio
error = float(np.max(np.abs(total-mix)))
assert error < 10/8388608
dc = np.mean(mix,axis=0)
assert np.max(np.abs(dc)) < .001
end_peak = float(np.max(np.abs(mix[-int(.1*rate):])))
assert end_peak < .001
correlation = float(np.corrcoef(mix.T)[0,1])
mono = np.mean(mix,axis=1)
mono_loss = float(20*np.log10(np.sqrt(np.mean(mono**2))/np.sqrt(np.mean(mix**2))))
assert mono_loss > -3
exe = imageio_ffmpeg.get_ffmpeg_exe()
r = subprocess.run([exe,'-hide_banner','-nostats','-i',str(out/'Afterglow.wav'),
                    '-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True)
summary = r.stderr[r.stderr.rfind('Summary:'):]
(out/'loudness.txt').write_text(summary,encoding='utf-8')
# Check that the actual compressed deliverable decodes cleanly.
subprocess.run([exe,'-v','error','-i',str(out/'Afterglow.mp3'),'-f','null','-'],check=True)
report = dict(duration_seconds=len(mix)/rate,sample_rate=rate,channels=2,
              wav_bits=sf.info(out/'Afterglow.wav').subtype,
              aligned_stems=len(info['stems']),maximum_stem_sum_error=error,
              maximum_stem_sum_error_in_pcm24_units=error*8388608,
              sample_peak_dbfs=float(20*np.log10(np.max(np.abs(mix)))),
              dc_per_channel=dc.tolist(),stereo_correlation=correlation,
              mono_rms_change_db=mono_loss,final_100ms_peak=end_peak,
              mp3_decode='passed',listening='Unavailable: active model does not support audio input')
(out/'qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
print(summary)
