"""Episode 4: ElevenLabs takes -> trimmed line wavs + timing.json. python voices_ep4.py <raw_dir> <out_dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from script4 import LINES
raw, out = sys.argv[1:3]; SR = 24000
W = dict(tease=('max', 0, 2.6), intro=('max', 3.2, 8.2), dale=('max', 8.62, 11.2), q1=('max', 11.75, 15.3), a1=('max', 15.93, 17.75), q2=('max', 18.48, 23.05), a2=('max', 23.78, 25.2), q3=('max', 25.86, 29.65), a3=('max', 29.93, 33.8), tieline=('max', 34.42, 36.3),
  loser2=('max', 36.82, 38.6), back=('max', 39.3, 41.95), mummy=('max', 42.95, 44.45), after2=('max', 45.2, 47.1), next=('max', 47.95, 51.3), next2=('max', 51.42, 54.2), plug=('plug', 0, 9),
  ron1=('dale', 0, 2.2), a2_dale=('dale', 3.4, 6.2), did=('dale', 7.0, 8.1), tie=('dale', 8.9, 12.75), turn=('dale', 13.2, 16.6), fact=('dale', 16.98, 20.85), joints=('dale', 21.4, 23.8), dale2=('priya', 0, 2.3), loser=('priya', 3.45, 7.2), after=('priya', 8.35, 10.03), a1_ron=('ron', 0, 2.0), after3=('ron', 3.3, 4.6))
RAW = {}; FAST = {'intro', 'q1', 'q2', 'q3', 'a3', 'fact', 'next', 'tie', 'turn'}      # 7% quicker, same pitch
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
    if sid in FAST: sf.write(f'{out}/_.wav', a, SR); a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{out}/_.wav', '-af', 'atempo=1.07', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
    sf.write(f'{out}/l{i:02d}.wav', a, SR); d = len(a) / SR; h = SR // 30; env = [float(np.sqrt(np.mean(a[q:q + h] ** 2))) for q in range(0, len(a), h)]
    pause = max(q5(t + d + pause), q5(t + d + .149)) - t - d
    ws = [w for s in WM.transcribe(resample_poly(a, 2, 3).astype('float32'), word_timestamps=True)[0] for w in s.words]; tw = txt.split()
    rec = dict(i=i, shot=sid, who=who, text=txt, t0=t, t1=t + d, end=t + d + pause, env=[round(x / max(env), 3) for x in env])
    if len(ws) == len(tw): rec['w0'] = [round(t + float(w.start), 3) for w in ws]
    T.append(rec); print(f"{t:6.2f} {sid:9s} {d:4.2f} {'W' if 'w0' in rec else '-'} {txt}  <<{' '.join(w.word.strip() for w in ws)}>>"); t = round(t + d + pause, 3)
json.dump(dict(total=t, lines=T), open(f'{out}/timing.json', 'w')); print('total', round(t, 2))
