"""Mouth shapes for every speaking character, 30 a second, from the loudness and the letters of each word."""
import json, os, subprocess, numpy as np, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); words = json.load(open(D + '/words.json')); out = {}
for f in ('mum', 'owner', 'doc', 'friend', 'you', 'red', 'cop', 'crew', 'pilot', 'owner2', 'friend2', 'you2'):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{f}.mp3', '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout, np.float32)
    n = len(a) // 800; e = np.sqrt((a[:n * 800].reshape(n, 800) ** 2).mean(1)); e = np.clip(e / np.percentile(e[e > .005], 88), 0, 1.15) ** .75; e[e < .12] = 0; wide = np.full(n, .55)
    for w, s, t in words[f]:
        if w[0] == '[' or w[-1] == ']': continue
        L = re.sub('[^a-z]', '', w.lower()) or 'a'
        for i in range(int(s * 30), min(n, int(t * 30) + 1)):
            c = L[min(len(L) - 1, int((i / 30 - s) / max(.05, t - s) * len(L)))]
            wide[i] = {'o': .05, 'u': .1, 'w': .05, 'q': .1, 'e': .95, 'i': .9, 'y': .85, 'a': .65, 's': .8, 'c': .75}.get(c, .5)
            if c in 'mbp': e[i] *= .12
            elif c in 'fv': e[i] *= .35
            elif c in 'aeo': e[i] = min(1.15, e[i] * 1.15)
    k = np.array([.2, .6, .2]); out[f] = {'open': [round(float(v), 2) for v in np.convolve(e, k, 'same')], 'wide': [round(float(v), 2) for v in np.convolve(wide, k, 'same')]}
json.dump(out, open(D + '/lips.json', 'w'), separators=(',', ':'))
