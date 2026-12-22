"""Episode 2: ElevenLabs takes -> trimmed line wavs + timing.json. python voices3.py <raw_dir> <out_dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from script2 import LINES
raw, out = sys.argv[1:3]; SR = 24000
W = dict(tease=('ronB', 1.0, 2.85), tease3=('ronA', 3.38, 5.25), intro=('maxA', .02, 4.6), dale=('maxA', 5.4, 7.5), dale2=('daleB', .1, 2.1), ron1=('ronB', 5.85, 8.3), q1=('maxA', 8.28, 12.7), a1=('maxA', 13.65, 15.95), a1_pri=('priA', .05, 1.3), a1_ron=('ronB', 8.95, 11.0), q2=('maxA', 16.8, 21.3), a2=('maxA', 22.15, 23.9),
  a2_dale=('daleB', 3.5, 6.8), q3=('maxB', 23.5, 26.35), a3=('maxA', 28.35, 29.9), loser=('maxA', 30.6, 34.0), loser2=('ronB', 11.55, 13.55), tie=('maxA', 34.7, 38.5), turn=('maxA', 39.25, 42.2), back=('ronB', 14.25, 17.6), joints=('maxA', 43.0, 44.8), mummy=('ronB', 19.55, 20.85), fact=('maxA', 45.6, 48.7),
  dinner=('priA', 2.2, 5.04), after=('maxA', 49.45, 51.4), after2=('ronB', 21.28, 23.1), next=('maxA', 52.15, 56.5), next2=('maxA', 56.68, 59.6))
RAW = {}; FAST = {'intro', 'q1', 'q2', 'q3', 'fact', 'next', 'tie'}      # 7% quicker, same pitch
def load(n):
    if n not in RAW: RAW[n] = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{raw}/{n}.mp3', '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
    return RAW[n]
def cut(n, a, b, gap):
    x = load(n)[int(a * SR):int(b * SR)].copy(); h = 240; e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)]); th = min(.008, .05 * e.max()); on = np.flatnonzero(e > th); lo, hi = max(on[0] - 3, 0), min(on[-1] + 10, len(e)); keep = []; g = 0
    for i in range(lo, hi):
        g = 0 if e[i] > th else g + 1
        if g * .01 <= gap: keep.append(x[i * h:i * h + h])
    y = np.concatenate(keep); y[:120] *= np.linspace(0, 1, 120); y[-600:] *= np.linspace(1, 0, 600); return y / np.abs(y).max() * .9
from faster_whisper import WhisperModel
WM = WhisperModel('base.en', compute_type='int8'); t = 0.; T = []
for i, (sid, who, txt, sp, pause) in enumerate(LINES):
    q5 = lambda x: round(x / .2) * .2      # cuts land on half beats of the 150 BPM track
    if who is None: pause = q5(pause); T.append(dict(i=i, shot=sid, who=None, text='', t0=t, t1=t, end=t + pause)); t += pause; continue
    a = cut(*W[sid], .20)
    if sid in FAST: sf.write(f'{out}/_.wav', a, SR); a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{out}/_.wav', '-af', 'atempo=1.07', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
    sf.write(f'{out}/l{i:02d}.wav', a, SR); d = len(a) / SR; h = SR // 30; env = [float(np.sqrt(np.mean(a[q:q + h] ** 2))) for q in range(0, len(a), h)]
    pause = max(q5(t + d + pause), q5(t + d + .149)) - t - d
    ws = [w for s in WM.transcribe(resample_poly(a, 2, 3).astype('float32'), word_timestamps=True)[0] for w in s.words]; tw = txt.split()
    rec = dict(i=i, shot=sid, who=who, text=txt, t0=t, t1=t + d, end=t + d + pause, env=[round(x / max(env), 3) for x in env])
    if len(ws) == len(tw): rec['w0'] = [round(t + float(w.start), 3) for w in ws]
    T.append(rec); print(f"{t:6.2f} {sid:9s} {d:4.2f} {'W' if 'w0' in rec else '-'} {txt}  <<{' '.join(w.word.strip() for w in ws)}>>"); t = round(t + d + pause, 3)
json.dump(dict(total=t, lines=T), open(f'{out}/timing.json', 'w')); print('total', round(t, 2))
