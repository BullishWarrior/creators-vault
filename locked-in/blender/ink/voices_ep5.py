"""Episode 5: ElevenLabs takes -> trimmed line wavs + timing.json. python voices_ep5.py <raw_dir> <out_dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from script5 import LINES
raw, out = sys.argv[1:3]; SR = 24000
W = dict(tease2=('max', .1, 1.6), intro=('max', 2.8, 8.5), dale=('max', 9.0, 13.0), q1=('max', 13.6, 16.95), a1=('max', 17.45, 19.5), q2=('max', 19.9, 24.25), a2=('max', 24.8, 26.4), q3=('max', 26.65, 29.3), a3=('max', 29.9, 32.05), loser=('max', 32.4, 35.95),
  tie=('max', 36.4, 39.2), turn=('max', 39.7, 43.85), fact=('max', 44.3, 49.6), joints=('max', 49.95, 51.0), after2=('max', 51.7, 53.8), next=('max', 54.3, 58.1), next2=('max', 58.45, 61.04), plug=('plug', 0, 9),
  ron1=('ron', 0, 1.2), a1_ron=('ron', 2.55, 4.15), loser2=('ron', 5.3, 6.15), back=('ron', 7.05, 9.15), mummy=('ron', 9.8, 11.4), after3=('ron', 12.1, 13.76), dale2=('dale', .2, 1.8), a2_dale=('dale', 2.7, 5.35), after=('dale', 6.2, 7.68), a3_pri=('priya', 0, 2.32))
RAW = {}; FAST = {'intro', 'dale', 'q1', 'q2', 'q3', 'loser', 'fact', 'next', 'tie', 'turn'}      # 7% quicker, same pitch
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
