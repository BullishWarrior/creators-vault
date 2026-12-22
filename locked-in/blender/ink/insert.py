"""Insert the plug shot before 'tie' in an already rendered episode, reusing every other frame.
python insert.py <timing_in> <timing_out> <frames_in> <frames_out> <slot seconds, multiple of .8> [voice wav] [lines_dir]"""
import sys, json, os, copy
a, b, fi, fo, slot = *sys.argv[1:5], float(sys.argv[5]); wav = sys.argv[6] if len(sys.argv) > 6 else None; TM = json.load(open(a)); L = TM['lines']
assert abs(slot / .8 - round(slot / .8)) < 1e-6, 'bop tilt repeats every 0.8 s'
k = next(i for i, l in enumerate(L) if l['shot'] == 'tie'); T0 = L[k]['t0']; new = dict(i=99, shot='plug', who='MAX', text='Also, if you want to make videos like these, the tool is on my page.', t0=T0, t1=T0 + slot - .5, end=T0 + slot, env=[0.] * int(30 * (slot - .5)))
if wav:
    import soundfile as sf, numpy as np; x, sr = sf.read(wav); h = sr // 30; e = [float(np.sqrt(np.mean(x[q:q + h] ** 2))) for q in range(0, len(x), h)]; new.update(t1=T0 + len(x) / sr, env=[round(v / max(e), 3) for v in e]); assert len(x) / sr < slot - .1
out = L[:k] + [new]
for l in L[k:]:
    l = copy.deepcopy(l); [l.__setitem__(q, round(l[q] + slot, 3)) for q in ('t0', 't1', 'end')]
    if 'w0' in l: l['w0'] = [round(w + slot, 3) for w in l['w0']]
    out.append(l)
json.dump(dict(total=round(TM['total'] + slot, 3), lines=out), open(b, 'w')); os.makedirs(fo, exist_ok=True); n0, d, N = round(T0 * 15), round(slot * 15), round(TM['total'] * 15)
for i in range(N):
    for s in ('', 'h'):
        for e in ('jpg', 'json'):
            q = f'{fo}/{i + (d if i >= n0 else 0):05d}{s}.{e}'
            if not os.path.exists(q): os.link(f'{fi}/{i:05d}{s}.{e}', q)
print('new frames', n0, 'to', n0 + d - 1, 'total', N + d)
