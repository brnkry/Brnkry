"""Ses: Jon + ElevenLabs müziği (bölümlere oturtulmuş, sakin) + az sayıda yumuşak efekt. python3 ton.py AUS.wav STIMME.wav MUSIK.mp3"""
import sys, subprocess, numpy as np
from kurgu import S, ST, SON, EN
from scipy.signal import butter, sosfiltfilt, sosfilt
sr = 48000; N = int(SON * sr); A = '../../../'
def load(f, c=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(c), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').reshape(-1, c).copy()
rng = np.random.default_rng(4); fl = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x, axis=0)
def put(d, s, t, g=1.):
    i = max(0, int(t * sr)); j = min(N, i + len(s))
    if j > i: d[i:j] += s[:j - i] * g
norm = lambda y: (y / np.abs(y).max()).astype('f4')
rms = lambda x: np.sqrt((x ** 2).mean())
def hall(y, d=2.6, w=.45):   # oda kuyruğu
    n = int(d * sr); h = fl(rng.normal(0, 1, (n, 2)), 120, 3800) * np.exp(-np.arange(n) / sr * 5.2 / d)[:, None]; h /= np.sqrt((h ** 2).sum(0)); y = np.vstack([y, np.zeros((n, 2))]); L = 2 ** int(np.ceil(np.log2(len(y) + n))); return norm(y + w * np.fft.irfft(np.fft.rfft(y, L, 0) * np.fft.rfft(h, L, 0), L, 0)[:len(y)])
# --- müzik: iki kısım, geçiş 5. bölümün (Lichttest) başında; yavaş seviye dengeleme
M = load(sys.argv[3]); kap = [ST[j] for j, s in enumerate(S) if any(y[0] == 'K' for y in s[2])]
def seviye(x):
    e = np.sqrt(np.convolve((x ** 2).mean(1)[::480], np.ones(900) / 900, 'same') + 1e-9); g = np.clip((np.percentile(e, 60) / e) ** .62, .55, 6.5); return x * np.interp(np.arange(len(x)), np.arange(len(g)) * 480, g)[:, None]
BAS = 63.9   # müzik ilk saniyeden duyulur: eserin sessiz girişi atlanır
a1 = seviye(M[int(BAS * sr):int(178.5 * sr)]); a2 = seviye(M[int(191.6 * sr):]); m = np.zeros((N, 2), 'f4'); a1 /= rms(a1); a2 /= rms(a2)
def yumusak(x, a, b): k = int(a * sr); x[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]; k = int(b * sr); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; return x
t2 = kap[3] - 1.0; g = t2 + 5 - len(a1) / sr; b1 = seviye(M[int(32 * sr):int((32 + g + 5) * sr)]); b1 /= rms(b1)
print('köprü %.1f sn, son %.1f' % (g, t2 + len(a2) / sr))
put(m, yumusak(a1[:int((t2 + 5) * sr)], .03, 6), 0) if g <= 0 else (put(m, yumusak(a1.copy(), .03, 5), 0), put(m, yumusak(b1, 5, 5), t2 - g))
a2 = a2[:max(1, int((432 - t2) * sr))]; put(m, yumusak(a2, 4.5, 5), t2)
if t2 + len(a2) / sr < SON - 1: e = yumusak(seviye(M[int(127.9 * sr):int((127.9 + SON - t2 - len(a2) / sr + 5) * sr)]), 5, 4); e /= rms(e); put(m, e, SON - len(e) / sr)
# --- efektler: hepsi sentez ya da arşivden, sakin
def nabiz(d=3.2, f0=46): t = np.arange(int(d * sr)) / sr; y = np.sin(2 * np.pi * f0 * t) * np.minimum(t / .10, 1) * np.exp(-t * 1.7); return hall(np.repeat(y[:, None], 2, 1), 3., .35)
def nefes(d=1.6, a=160, b=900): n = int(d * sr); y = fl(rng.normal(0, 1, (n, 2)), a, b) * (np.sin(np.linspace(0, np.pi, n)) ** 2.6)[:, None]; return norm(y)
def uzak(d=5.): n = int(d * sr); t = np.arange(n) / sr; y = fl(rng.normal(0, 1, (n, 2)), 28, 150) * (np.minimum(t / .06, 1) * (np.exp(-t * 1.3) + .35 * np.exp(-np.maximum(t - .9, 0) * 1.6) * (t > .9)))[:, None]; return hall(y, 3.4, .8)
def metal():
    t = np.arange(int(1.6 * sr)) / sr; y = sum(g * np.sin(2 * np.pi * f * t + f) * np.exp(-t * k) for f, g, k in ((1240, 1, 9), (2170, .7, 13), (3390, .5, 17), (4870, .35, 24), (640, .6, 11))); y += rng.normal(0, 1, len(t)) * np.exp(-t * 120) * 1.4; return hall(np.repeat(y[:, None], 2, 1), 1.6, .35)
def pres(): t = np.arange(int(1. * sr)) / sr; y = np.sin(2 * np.pi * 62 * t) * np.exp(-t * 9) + fl(rng.normal(0, 1, len(t)), 200, 1800) * np.exp(-t * 26) * .5; return hall(np.repeat(y[:, None], 2, 1), 1.4, .3)
kagit = [norm(load(A + f'serie/teil02_sfx/{x}.mp3')) for x in ('turn1', 'slide1', 'turn2', 'slide2')]
fx = np.zeros((N, 2), 'f4'); say = {}; nb = na = 0
for j, s in enumerate(S):
    n = type(s[1]).__name__; q = ST[j]; g = s[3]; ph = s[0]
    if g == 'b' and j: put(fx, nabiz(3.4, (44, 49, 41)[nb % 3]), q + .35, .26); nb += 1
    if n == 'Belge': put(fx, kagit[na % 4], q + .02, .11); na += 1
    if n == 'Einschlag': put(fx, metal(), q + s[1].th, .20); put(fx, pres(), q + s[1].th, .16)
    if ph in ('Gegen die Artillerie', 'an die Truppen vor', 'Als der Erste Weltkrieg begann', 'Wandert es zur Seite', 'Drei gleiche Köpfe'): put(fx, uzak(), q + .25, .20)
    if ph.startswith('denn Schrapnell'): put(fx, uzak(4.), q + .9, .16); put(fx, uzak(4.), q + 2.6, .11)
    if ph.startswith('wurde in mehreren'): put(fx, pres(), q + .35, .15)
    if ph.startswith('Zum Schluss wurde'): put(fx, metal(), q + 1.2, .10)
    if g in 'sl': put(fx, nefes(1.9, 140, 620), q - .35, .035)
v = load(sys.argv[2], 1); lo = sosfiltfilt(butter(2, 72, 'high', fs=sr, output='sos'), v[:, 0]); v = (lo / rms(lo[np.abs(lo) > .01]) * .125).astype('f4'); a = np.zeros((N, 2), 'f4'); put(a, np.repeat(v[:, None], 2, 1), 0)
e = np.abs(a[:, 0][::480]); w = np.exp(-np.linspace(-2, 2, 90) ** 2); e = np.convolve(np.clip(np.convolve(e, np.ones(30) / 30, 'same') / .02, 0, 1), w / w.sum(), 'same'); e = np.interp(np.arange(N), np.arange(len(e)) * 480, e)[:, None]
mu = m / rms(m) * .062; mu *= (1 + .7 * np.exp(-np.maximum(np.arange(N) / sr - 1.2, 0) / 1.5))[:, None]; w8 = 8 * sr; print('müzik seviyesi 8 sn aralıklarla (dB):', [round(float(20 * np.log10(rms(mu[i:i + w8]) + 1e-9))) for i in range(0, N, w8)]); o = mu * (1 - .60 * e) + fx * (1 - .25 * e) + a; k = int(1.6 * sr); o[-k:] *= np.linspace(1, 0, k)[:, None]
db = lambda x: 20 * np.log10(rms(x) + 1e-9); sp = e[:, 0] > .9; print('ses %.1f dB, altında müzik %.1f dB, boşlukta müzik %.1f dB' % (db(a[sp]), db((mu * (1 - .6 * e))[sp]), db((mu * (1 - .6 * e))[~sp])))
raw = sys.argv[1] + '.raw.wav'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', raw], input=o.astype('f4').tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', 'loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000', sys.argv[1]]); subprocess.run(['rm', '-f', raw]); print('ok', len(o) / sr)
