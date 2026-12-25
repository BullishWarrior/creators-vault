"""Episode 8: ElevenLabs takes -> trimmed line wavs + timing.json. python voices_ep8.py <raw_dir> <out_dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from script8 import LINES
raw, out = sys.argv[1:3]; SR = 24000
W = dict(intro=('max', 0, 4.45), q1=('max', 5.0, 9.6), a1=('max', 10.05, 12.2), q2=('max', 12.65, 17.75), a2=('max', 18.02, 19.8), q3=('max', 20.15, 23.75), a3=('max', 24.25, 26.2), loser=('max', 26.85, 31.2), tie=('max', 31.5, 35.95), fact=('max', 36.4, 41.2), joints=('max', 41.38, 43.85), mummy=('max', 44.05, 46.45), next=('max', 46.55, 51.55), next2=('max', 51.85, 54.32), plug=('plug', 0, 9),
  priya2=('priya', 0, 3.2), after2=('priya', 3.9, 7.44), tease2=('ron', 0, 1.7), ron1=('ron', 2.6, 3.8), a2_ron=('ron', 4.7, 6.5), loser2=('ron', 7.3, 8.3), pops=('ron', 10.85, 12.7), after3=('ron', 13.5, 14.72), back=('dale', 0, 1.5), dale3=('dale', 2.6, 4.56))
RAW = {}; FAST = {'intro', 'q1', 'q2', 'q3', 'loser', 'plug', 'tie', 'fact', 'next', 'next2', 'priya2', 'after2'}      # 12% quicker, same pitch
def load(n):
    if n not in RAW: RAW[n] = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{raw}/{n}.' + ('wav' if n == 'plug' else 'mp3'), '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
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
    if sid in FAST: sf.write(f'{out}/_.wav', a, SR); a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{out}/_.wav', '-af', 'atempo=1.12', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
    sf.write(f'{out}/l{i:02d}.wav', a, SR); d = len(a) / SR; h = SR // 30; env = [float(np.sqrt(np.mean(a[q:q + h] ** 2))) for q in range(0, len(a), h)]
    pause = max(q5(t + d + pause), q5(t + d + .149)) - t - d
    ws = [w for s in WM.transcribe(resample_poly(a, 2, 3).astype('float32'), word_timestamps=True)[0] for w in s.words]; tw = txt.split()
    rec = dict(i=i, shot=sid, who=who, text=txt, t0=t, t1=t + d, end=t + d + pause, env=[round(x / max(env), 3) for x in env])
    if len(ws) == len(tw): rec['w0'] = [round(t + float(w.start), 3) for w in ws]
    T.append(rec); print(f"{t:6.2f} {sid:9s} {d:4.2f} {'W' if 'w0' in rec else '-'} {txt}  <<{' '.join(w.word.strip() for w in ws)}>>"); t = round(t + d + pause, 3)
json.dump(dict(total=t, lines=T), open(f'{out}/timing.json', 'w')); print('total', round(t, 2))
