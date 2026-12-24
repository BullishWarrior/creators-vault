"""Episode 6: ElevenLabs takes -> trimmed line wavs + timing.json. python voices_ep6.py <raw_dir> <out_dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from script6 import LINES
raw, out = sys.argv[1:3]; SR = 24000
W = dict(tease2=('max', 0, 2.2), intro=('max', 2.7, 7.6), q1=('max', 7.95, 12.3), a1=('max', 12.4, 14.3), q2=('max', 14.6, 19.5), a2=('max', 19.6, 21.0), q3=('max', 21.45, 24.9), a3=('max', 25.1, 27.1), loser=('max', 27.55, 31.1), tie=('max', 31.55, 34.75), turn=('max', 35.1, 38.95), fact=('max', 39.15, 45.0), joints=('max', 45.45, 47.0), after2=('max', 47.35, 49.3), next=('max', 49.8, 53.5), next2=('max', 53.7, 54.8), plug=('plug', 0, 9),
  after3=('ron', 0, 1.92), dale=('dale', 0, 1.9), a1_dale=('dale', 3.35, 5.7), a2_dale=('dale', 6.85, 8.8), loser2=('dale', 9.9, 12.0), back=('dale', 13.05, 15.1), mummy=('dale', 15.95, 18.64))
RAW = {}; FAST = {'intro', 'q1', 'q2', 'q3', 'loser', 'fact', 'next', 'tie', 'turn'}      # 7% quicker, same pitch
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
