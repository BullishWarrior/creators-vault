"""ElevenLabs takes -> trimmed line wavs + timing.json. python voices2.py <raw_dir> <out_dir>"""
import sys, json, re, subprocess, numpy as np, soundfile as sf
from script1 import LINES
raw, out = sys.argv[1:3]; SR = 24000
W = {'tease_bull': [('max1a', .05, 2.6)], 'tease_trio': [('max1a', 3.2, 5.75)], 'intro': [('max1a', 6.5, 9.2)], 'intro2': [('max1a', 9.4, 13.2)], 'meet_ron': [('max1a', 13.65, 14.8), ('ron', 1.25, 3.7)], 'meet_priya': [('max1a', 15.0, 15.95), ('priya', 0, 2.64)], 'meet_dale': [('max1a', 16.3, 18.1), ('dale', 0, 2.6)],
     'machine': [('max1a', 18.45, 22.0)], 'machine2': [('max1a', 22.35, 25.7)], 'q1': [('max1a', 25.95, 29.1)], 'a1': [('max1a', 29.5, 30.65)], 'a1_dale': [('dale', 3.7, 5.4)], 'q2': [('max1a', 30.9, 35.4)], 'a2': [('max1a', 35.75, 37.5)], 'a2_ron': [('ron', 4.5, 6.6)],
     'q3': [('max2b', 0, 4.9)], 'a3': [('max2b', 5.65, 7.9)], 'scores': [('max2b', 8.55, 12.1)], 'loser': [('max2b', 12.2, 15.5)], 'loser2': [('dale', 6.25, 8.0)], 'fire': [('max2b', 15.8, 19.5)], 'inside': [('max2b', 19.95, 23.8)], 'inside2': [('dale', 8.8, 11.2)], 'roar': [('max2b', 24.05, 27.1)],
     'fact': [('max2b', 27.55, 32.5)], 'after': [('max2b', 32.8, 34.8)], 'after2': [('dale', 11.75, 13.2)], 'next': [('max2b', 35.15, 39.2)], 'next2': [('max2b', 39.45, 43.36)]}
PAUSE = dict(meet_ron=1.25, meet_priya=.95, meet_dale=2.0, a1_dale=1.5, a2_ron=1.5, loser2=1.9, inside2=1.5, after2=2.5, next2=1.7)          # held for the laugh
SIL = dict(tease_eyes=1.75)
def load(n): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{raw}/{n}.mp3', '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
RAW = {n: load(n) for n in ('max1a', 'max2b', 'ron', 'dale', 'priya')}
def cut(n, a, b, maxgap=.30):
    x = RAW[n][int(a * SR):int(b * SR)].copy(); h = 240; e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)]); on = np.flatnonzero(e > .008); lo, hi = max(on[0] - 3, 0), min(on[-1] + 10, len(e)); keep = []; g = 0
    for i in range(lo, hi):
        g = 0 if e[i] > .008 else g + 1
        if g * .01 <= maxgap: keep.append(x[i * h:i * h + h])
    y = np.concatenate(keep); f = 120; y[:f] *= np.linspace(0, 1, f); y[-600:] *= np.linspace(1, 0, 600); return y / np.abs(y).max() * .9
from faster_whisper import WhisperModel
WM = WhisperModel('base.en', compute_type='int8'); from scipy.signal import resample_poly
t = 0.; T = []; cnt = {}
for i, (sid, who, txt, sp, pause) in enumerate(LINES):
    if who is None: pause = SIL.get(sid, pause); T.append(dict(i=i, shot=sid, who=None, text='', t0=t, t1=t, end=t + pause)); t += pause; continue
    j = cnt.get(sid, 0); cnt[sid] = j + 1; last = j == len(W[sid]) - 1; a = cut(*W[sid][j], maxgap=.5 if sid in ('scores', 'loser') else .30); pause = PAUSE.get(sid, pause) if last else pause
    sf.write(f'{out}/l{i:02d}.wav', a, SR); d = len(a) / SR; h = SR // 30; env = [float(np.sqrt(np.mean(a[q:q + h] ** 2))) for q in range(0, len(a), h)]
    ws = [w for s in WM.transcribe(resample_poly(a, 2, 3).astype('float32'), word_timestamps=True)[0] for w in s.words]; tw = txt.split(); heard = ' '.join(w.word.strip() for w in ws)
    rec = dict(i=i, shot=sid, who=who, text=txt, t0=t, t1=t + d, end=t + d + pause, env=[round(x / max(env), 3) for x in env])
    if len(ws) == len(tw): rec['w0'] = [round(t + float(w.start), 3) for w in ws]
    T.append(rec); print(f"{t:6.2f} {sid:11s} {who:7s} {d:4.2f} {'W' if 'w0' in rec else '-'} {txt}  <<{heard}>>"); t += d + pause
json.dump(dict(total=t, lines=T), open(f'{out}/timing.json', 'w')); print('total', round(t, 2))
D = lambda a, b: sf.write
for n, a, b in (('x_help', 14.0, 15.75), ('x_no', 16.3, 18.35), ('x_aah', 18.8, 20.3)): sf.write(f'{out}/{n}.wav', cut('dale', a, b), SR)
