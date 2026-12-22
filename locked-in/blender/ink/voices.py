"""local TTS (Kokoro, Apache-2.0). python voices.py <model_dir> <out_dir> -> line wavs + timing.json (with 30 fps mouth envelope)"""
import sys, json, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
from script1 import *
md, out = sys.argv[1:3]; K = Kokoro(f'{md}/kokoro-v1.0.onnx', f'{md}/voices-v1.0.bin'); t = 0.; T = []; SR = 24000; mix = {k: [] for k in VOICE}
for i, (sid, who, txt, sp, pause) in enumerate(LINES):
    if who is None: T.append(dict(i=i, shot=sid, who=None, text='', t0=t, t1=t, end=t + pause)); t += pause; continue
    v, base = VOICE[who]; p = PITCH[who]; a, sr = K.create(txt, voice=v, speed=sp * base / p, lang='en-gb' if v[0] == 'b' else 'en-us')
    if p != 1: a = resample_poly(a, 100, int(round(100 * p)))            # speaking slower + resampled up = higher voice, same length
    e = np.abs(a) > .012; k = np.flatnonzero(e); a = a[max(k[0] - 600, 0):k[-1] + 1500]; a = a / np.abs(a).max() * .9
    sf.write(f'{out}/l{i:02d}.wav', a, sr); d = len(a) / sr; h = sr // 30; env = [float(np.sqrt(np.mean(a[j:j + h] ** 2))) for j in range(0, len(a), h)]
    T.append(dict(i=i, shot=sid, who=who, text=txt, t0=t, t1=t + d, end=t + d + pause, env=[round(x / max(env), 3) for x in env])); t += d + pause
json.dump(dict(total=t, lines=T), open(f'{out}/timing.json', 'w')); print('total', round(t, 2)); [print(f"{l['t0']:6.2f} {l['shot']:11s} {l['who'] or '-':7s} {l['text']}") for l in T]
