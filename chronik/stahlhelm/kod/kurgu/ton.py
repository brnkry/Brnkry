"""Müzik (haftalık videoların müziği) + sentez geçiş sesleri. python3 ton.py AUS.wav [SES.mp3]"""
import sys, subprocess, numpy as np
from kurgu import S, ST, SON, EN
from scipy.signal import butter, sosfilt
sr = 48000; N = int(SON * sr); A = '../../../tagfuertag/assets/musik/'
def load(f, c=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(c), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').reshape(-1, c).copy()
rng = np.random.default_rng(4); fl = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x, axis=0)
def put(d, s, t, g=1.):
    i = max(0, int(t * sr)); j = min(N, i + len(s))
    if j > i: d[i:j] += s[:j - i] * g
kap = [ST[j] for j, s in enumerate(S) if any(y[0] == 'K' for y in s[2])]
m = np.zeros((N, 2), 'f4'); I = load(A + 'intro_musik_2026-12-14.mp3'); off = 106.9 - (kap[0] + .2); seg = I[int(off * sr):int((off + kap[0] + 3) * sr)]; k = int(1.0 * sr); seg[:k] *= np.linspace(0, 1, k)[:, None]; k = int(2.8 * sr); seg[-k:] *= np.linspace(1, 0, k)[:, None]; put(m, seg, 0)
B = [load(A + f'devam_musik_{x}_2026-12-14.mp3') for x in 'AB']; t = kap[0] + 1.2; n = 0
while t < SON:
    b = B[n % 2].copy(); f = int(2.5 * sr); b[:f] *= np.sin(np.linspace(0, np.pi / 2, f))[:, None]; b[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]; put(m, b, t); t += len(b) / sr - 2.5; n += 1
f = int(5 * sr); m[-f:] *= np.linspace(1, 0, f)[:, None]
fx = np.zeros((N, 2), 'f4')
def woosh(d, lo, hi):
    n = int(d * sr); x = rng.normal(0, 1, (n, 2)); e = np.sin(np.linspace(0, np.pi, n)) ** 2.2; y = fl(x, lo, hi) * e[:, None]; p = np.linspace(-.6, .6, n); y[:, 0] *= 1 - p; y[:, 1] *= 1 + p; return (y / np.abs(y).max()).astype('f4')
def bum(d=2.2, f0=58):
    t = np.arange(int(d * sr)) / sr; y = np.sin(2 * np.pi * (f0 * t - 9 * t ** 2 / d)) * np.exp(-t * 2.4) + fl(rng.normal(0, 1, len(t)), 60, 420) * np.exp(-t * 9) * .7; y[:60] *= np.linspace(0, 1, 60); return np.repeat((y / np.abs(y).max())[:, None], 2, 1).astype('f4')
for j, s in enumerate(S):
    g = s[3]; q = ST[j]
    if g == 'b' and j: put(fx, bum(), q + .35, .42); put(fx, woosh(.9, 120, 900), q - .45, .12)
    elif g == 'z': put(fx, woosh(.7, 200, 1600), q - .15, .16)
    elif g == 'w': put(fx, woosh(.5, 400, 3200), q - .07, .15)
    elif g == 'f': put(fx, bum(1.4, 48), q, .40)
    if any(y[0] in 'WB' for y in s[2]): put(fx, bum(.5, 85), q + .35, .07)
rms = lambda x: np.sqrt((x ** 2).mean()); m *= .085 / rms(m); o = m + fx; a = np.zeros_like(o)
if len(sys.argv) > 2:
    v = load(sys.argv[2], 1); v *= .12 / rms(v[np.abs(v) > .01]); put(a, np.repeat(v, 2, 1), 0); e = np.abs(a[:, 0]); w = int(.25 * sr); e = np.convolve(e, np.ones(w) / w, 'same')[:N]; o = o * (1 - .72 * np.clip(e / .03, 0, 1))[:, None] + a
o = np.tanh(o * 1.1); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', sys.argv[1]], input=o.astype('f4').tobytes()); print('ok', len(o) / sr)
