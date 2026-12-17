"""Split ElevenLabs takes into per-line clips using the word timestamps the API returns.

Usage: python3 split_voices.py <meta.json> <dir with <generation_id>.mp3>
Writes public/audio/voice/<name>_<i>.wav (44.1k mono) and audio/voice_cues.json.
Each take is one prompt with lines separated by "[long pause]".
"""
import json, os, subprocess, sys
import numpy as np
from scipy.io import wavfile

SR = 44100
META, SRC = sys.argv[1], sys.argv[2]
meta = json.load(open(META))

# generation id -> (clip name, cue times for each line)
TAKES = {
    'zXyMYy7F0DwSiFd2QSjv': ('ep1_nar', [4.5, 8.5, 12.7, 25.5, 29.9, 37.1, 41.5, 49.9, 55.6]),
    'Jxeml0Yv3cnXFbf8L0vr': ('ep2_nar', [2.7, 6.6, 9.3, 13.3, 17.7, 22.7, 27.7, 32.2, 37.2, 42.2, 44.7, 48.7, 52.6, 55.4]),
    'nbhEZ1awAEe62JBBCiTS': ('ep3_nar', [2.7, 4.8, 7.4, 9.3, 12.2, 14.7, 18.2, 21.2, 25.2, 28.5, 32.1, 35.6, 38.4, 40.1,
                                         41.8, 45.0, 52.1, 56.4]),
    'uujcv8QkI9gvbyCn5mmU': ('dev', [17.1, 21.2]),
    'CIDyIGlMw2kU0Fp8zEbP': ('kai', [33.0]),
    'HzYlZUy5yK7XphWNezVU': ('principal', [0.3]),
}
# which episode each clip set plays in (principal plays in ep1 and ep3)
EPISODES = {'ep1_nar': [1], 'ep2_nar': [2], 'ep3_nar': [3], 'dev': [1], 'kai': [1], 'principal': [1, 3]}
EXTRA = {('principal', 3): [48.6]}

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32767

def lines(words):
    out, cur = [], []
    for w in words:
        t = w['text']
        if t.startswith('[long'):
            if cur: out.append(cur); cur = []
        elif t.startswith('[') or t.endswith(']'):
            continue
        else:
            cur.append(w)
    if cur: out.append(cur)
    return out

os.makedirs('public/audio/voice', exist_ok=True)
cues = {1: [], 2: [], 3: []}
for gid, (name, times) in TAKES.items():
    a = load(os.path.join(SRC, gid + '.mp3'))
    segs = lines(meta[gid]['words'])
    assert len(segs) == len(times), (name, len(segs), len(times))
    for i, seg in enumerate(segs):
        lo = segs[i - 1][-1]['end'] + 0.01 if i else 0.0
        hi = segs[i + 1][0]['start'] - 0.02 if i + 1 < len(segs) else len(a) / SR
        s = int(max(lo, seg[0]['start'] - 0.06) * SR); e = int(min(hi, seg[-1]['end'] + 0.22) * SR)
        clip = a[s:e].copy()
        f = int(0.01 * SR); clip[:f] *= np.linspace(0, 1, f); clip[-f * 4:] *= np.linspace(1, 0, f * 4)
        fn = f'{name}_{i:02d}.wav'
        wavfile.write(f'public/audio/voice/{fn}', SR, (clip * 32767).astype(np.int16))
        for ep in EPISODES[name]:
            ts = EXTRA.get((name, ep), [times[i]]) if name == 'principal' else [times[i]]
            for t in ts:
                cues[ep].append({'at': t, 'file': fn, 'text': ' '.join(w['text'] for w in seg)})
for ep in cues: cues[ep].sort(key=lambda c: c['at'])
json.dump(cues, open('audio/voice_cues.json', 'w'), indent=1)
for ep, cs in cues.items():
    for c in cs: print(ep, c['at'], c['file'], c['text'])
