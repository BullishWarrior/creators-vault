"""Split ElevenLabs takes into per-line clips and cue each line to its subtitle.

Usage: python3 split_voices.py <series.json> <dir with <generation_id>.mp3>
  series.json: SERIES dumped from src/det/Episode.tsx (subs, vote T) - see audio/dump_series.ts
Reads audio/voice_takes.json (generation id -> {name, segs:[[start,end,text]]}).
Writes public/audio/voice/<name>_<i>.wav and audio/voice_cues.json.
Each line is cued at the start of the subtitle whose text matches it best.
"""
import json, os, re, subprocess, sys
from difflib import SequenceMatcher
import numpy as np
from scipy.io import wavfile

SR = 44100
SERIES, SRC = json.load(open(sys.argv[1])), sys.argv[2]
TAKES = json.load(open('audio/voice_takes.json'))
EPS = {'ep1_nar': [1], 'ep1b_nar': [1], 'dev': [1], 'dev_b': [1], 'kai': [1], 'grimes': [1],
       'ep2_nar': [2], 'ep2b_nar': [2], 'ep3_nar': [3], 'ep3b_nar': [3], 'janitor': [3], 'principal': [1, 3]}
# lines with no subtitle: (name, index) -> {ep: time or 'vote+x'}
FIXED = {('ep1b_nar', 0): {1: 5.75}, ('ep1_nar', 8): {1: 'vote+0.3'}, ('ep2_nar', 13): {2: 'vote+0.4'},
         ('ep3_nar', 17): {3: 'vote+0.4'}}

norm = lambda s: re.sub(r'[^a-z0-9]', '', s.split('|')[-1].lower())

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32767

os.makedirs('public/audio/voice', exist_ok=True)
for f in os.listdir('public/audio/voice'): os.remove(os.path.join('public/audio/voice', f))
cues = {1: [], 2: [], 3: []}
used = {1: set(), 2: set(), 3: set()}
for gid, take in TAKES.items():
    name, segs = take['name'], take['segs']
    a = load(os.path.join(SRC, gid + '.mp3'))
    for i, (st, en, text) in enumerate(segs):
        lo = segs[i - 1][1] + 0.01 if i else 0.0
        hi = segs[i + 1][0] - 0.02 if i + 1 < len(segs) else len(a) / SR
        s = int(max(lo, st - 0.06) * SR); e = int(min(hi, en + 0.22) * SR)
        clip = a[s:e].copy()
        f = int(0.01 * SR); clip[:f] *= np.linspace(0, 1, f); clip[-f * 4:] *= np.linspace(1, 0, f * 4)
        fn = f'{name}_{i:02d}.wav'
        wavfile.write(f'public/audio/voice/{fn}', SR, (clip * 32767).astype(np.int16))
        for ep in EPS[name]:
            E = SERIES[ep - 1]
            fixed = FIXED.get((name, i), {})
            if ep in fixed:
                at = fixed[ep]
                if at is None: continue
                if isinstance(at, str): at = E['vote'] + float(at[5:])
            else:
                best = max(((SequenceMatcher(None, norm(text), norm(x)).ratio(), k, a0) for k, (a0, b0, x) in enumerate(E['subs'])
                            if k not in used[ep]), default=(0, None, None))
                assert best[0] > 0.7, (name, i, text, best)
                used[ep].add(best[1]); at = best[2]
            cues[ep].append({'at': round(at, 3), 'file': fn, 'dur': round(len(clip) / SR, 2), 'text': text})
for ep in cues: cues[ep].sort(key=lambda c: c['at'])
json.dump(cues, open('audio/voice_cues.json', 'w'), indent=1)
for ep, cs in cues.items():
    for j, c in enumerate(cs):
        nxt = cs[j + 1]['at'] if j + 1 < len(cs) else 1e9
        warn = '  <-- OVERLAP %.2f' % (c['at'] + c['dur'] - nxt) if c['at'] + c['dur'] > nxt + 0.05 else ''
        print(ep, '%6.2f' % c['at'], '%5.2f' % c['dur'], c['file'], c['text'], warn)
