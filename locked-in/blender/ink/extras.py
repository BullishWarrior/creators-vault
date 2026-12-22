"""crowd + off-script voice bits (Kokoro). python extras.py <model_dir> <out_dir>"""
import sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
md, o = sys.argv[1:3]; K = Kokoro(f'{md}/kokoro-v1.0.onnx', f'{md}/voices-v1.0.bin'); r = np.random.default_rng(3)
def say(t, v, sp=1, p=1.0): a, sr = K.create(t, voice=v, speed=sp / p, lang='en-gb' if v[0] == 'b' else 'en-us'); a = resample_poly(a, 100, int(100 * p)) if p != 1 else a; return a / np.abs(a).max()
def crowd(t, n=11, sp=1.0):
    out = np.zeros(24000 * 4); V = ['am_adam', 'am_michael', 'af_bella', 'af_sarah', 'bm_lewis', 'bf_isabella', 'am_fenrir', 'af_nicole', 'am_puck', 'bf_alice', 'af_sky']
    for i in range(n): a = say(t, V[i % len(V)], sp * r.uniform(.95, 1.05), r.uniform(.9, 1.12)); k = np.argmax(np.abs(a) > .05); a = a[k:]; j = int(r.uniform(0, .09) * 24000); m = min(len(a), len(out) - j); out[j:j + m] += a[:m]
    return out / np.abs(out).max()
sf.write(f'{o}/x_chant.wav', crowd('Locked in!', 11), 24000); sf.write(f'{o}/x_ooh.wav', crowd('Ooooooh!', 11, .8), 24000); sf.write(f'{o}/x_laugh.wav', crowd('Ha ha ha ha ha!', 11, 1.1), 24000)
sf.write(f'{o}/x_help.wav', say('Aaaah! Help! Let me out!', 'bm_daniel', 1.15, 1.17), 24000); sf.write(f'{o}/x_no.wav', say('No, no, no, no!', 'bm_daniel', 1.25, 1.17), 24000); sf.write(f'{o}/x_aah.wav', say('Aaaaaaaah!', 'bm_daniel', .8, 1.17), 24000)
