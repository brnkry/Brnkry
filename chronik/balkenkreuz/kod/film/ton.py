"""Tonmischung: Erzaehlung, Musik, echte Panzergeraeusche (DVIDS, gemeinfrei) und selbst erzeugte Geraeusche.

  python ton.py AUS.wav [bis] [stimme.mp3]
Pegel: Stimme -15 LUFS, Musik unter Sprache 17 LU tiefer (in Pausen 8), Umgebung 15 LU tiefer,
Geraeusche Spitze um -14 dBFS, ganzer Film -14 LUFS, Spitze hoechstens -1.5 dBTP.
"""
import sys, os, re, math, subprocess, functools, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.ndimage import binary_closing
from plan import BK
sr = 48000; HIER = os.path.dirname(os.path.abspath(__file__)); CH = HIER + '/../../../'; DV = BK + 'dvids/'
db = lambda d: 10 ** (d / 20); rms = lambda x: float(np.sqrt((x ** 2).mean()) + 1e-9)
def lade(f, c=2, a=0, d=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', f, '-ac', str(c), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').reshape(-1, c).copy()
def ff(x, af, aus=True): p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-af', af, '-f', *(('f32le', '-') if aus else ('null', '-'))], input=x.astype('f4').tobytes(), capture_output=True); return np.frombuffer(p.stdout, 'f4').reshape(-1, 2).copy() if aus else p.stderr.decode()
lufs = lambda x: float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ff(x, 'ebur128', False))[-1])
def band(x, a=None, b=None, o=2):
    if a: x = sosfilt(butter(o, a, 'high', fs=sr, output='sos'), x, axis=0)
    return sosfilt(butter(o, b, 'low', fs=sr, output='sos'), x, axis=0) if b else x
Z = lambda d: np.arange(int(d * sr)) / sr
def huell(n, auf, ab):                                                     # weiche Ein- und Ausblendung (s)
    h = np.ones(n); a, b = min(n, int(auf * sr)), min(n, int(ab * sr))
    if a: h[:a] *= np.sin(np.linspace(0, math.pi / 2, a))
    if b: h[-b:] *= np.cos(np.linspace(0, math.pi / 2, b))
    return h[:, None]
st = lambda m, p=0.: np.stack([m * math.cos((p + 1) * math.pi / 4), m * math.sin((p + 1) * math.pi / 4)], 1) * 2 ** .5   # p = -1 links ... 1 rechts
def spitze(x, d): return x / (np.abs(x).max() + 1e-9) * db(d)
rg = lambda s: np.random.default_rng(s)


# ------------------------------------------------------------------ echte Aufnahmen
STUECKE = dict(fahrt=('a', 92, 14), nah=('a', 150, 6), tief=('b', 82, 12), laut=('c', 116, 12), kette=('a', 3, 8), rollt=('b', 156, 11), schuss1=('a', 30.38, 1.9), schuss2=('a', 32.58, 1.9), schuss3=('a', 39.18, 1.9))
@functools.lru_cache(None)
def echt(n): f, a, d = STUECKE[n]; return lade(f'{DV}{f}.mp4', 2, a, d)
def motor(n, dauer, hoch=60, tief=5000, gang=None, seed=1):
    """Motor- und Kettengeraeusch beliebiger Laenge; gang(t) = Drehzahl (1 = echt, darunter Zeitlupe)"""
    q = echt(n); u = int(.9 * sr); w = np.linspace(0, 1, u)[:, None]; r = q[:-u].copy(); r[:u] = q[:u] * np.sqrt(w) + q[-u:] * np.sqrt(1 - w); t = Z(dauer); g = np.array([gang(x) for x in t[::480]]) if gang else np.ones(len(t[::480])); g = np.interp(t, t[::480], g); i = (np.cumsum(g) + rg(seed).integers(0, len(r))) % (len(r) - 1); k = i.astype(int); f = (i - k)[:, None]; x = r[k] * (1 - f) + r[k + 1] * f
    x = band(x, hoch, tief); l = np.interp(t, np.linspace(0, dauer, 7), rg(seed + 1).uniform(.8, 1.15, 7))[:, None]; return x / rms(x) * l
def knall(k=1): x = schuss(k); t = Z(len(x) / sr)[:, None][:len(x)]; h = np.exp(-np.maximum(0, t - .05) * 26); return x * h + band(x, None, 210, 3) * (1 - h) * 1.5      # Schuss, dessen Nachhall die Stimme frei laesst
def schuss(k=1, tief=None, hoch=None): x = echt(f'schuss{k}') * huell(len(echt(f'schuss{k}')), .001, 1.1); return band(x, hoch, tief) if tief or hoch else x


# ------------------------------------------------------------------ selbst erzeugt
def rausch(d, a, b, seed=0, o=2): x = rg(seed).normal(0, 1, (int(d * sr), 2)); x = band(x, a, b, o); return x / rms(x)
def bogen(n, p=.5, s=1.6): t = np.linspace(0, 1, n); h = np.where(t < p, t / p, (1 - t) / (1 - p)); return (np.sin(h * math.pi / 2) ** s)[:, None]
def platsch(seed=1):                                                       # Schlamm trifft die Linse
    d = .75; t = Z(d)[:, None]; g = rg(seed); x = rausch(d, 160, 2200, seed) * np.exp(-t * 17) * (1 - np.exp(-t * 900)) + rausch(d, 60, 420, seed + 1) * np.exp(-t * 11) * .9 + st(np.sin(2 * math.pi * (46 * t[:, 0] + 34 * (1 - np.exp(-t[:, 0] * 22)) / 22)) * np.exp(-t[:, 0] * 9)) * 1.5
    for _ in range(26): a = int(g.uniform(.03, .5) ** 1.4 * sr); l = int(g.uniform(.008, .028) * sr); q = np.sin(2 * math.pi * g.uniform(500, 2100) * np.arange(l) / sr * (1 + np.arange(l) / l * .5)) * np.hanning(l) * g.uniform(.1, .5); x[a:a + l] += st(q, g.uniform(-.8, .8))
    return x
def wisch(d, a=500, b=2400, seed=2, von=-.7, nach=.7, koernig=0.):         # Wischen / Reiben
    n = int(d * sr); x = rausch(d, a, b, seed); h = bogen(n, .42)
    if koernig: k = np.interp(np.arange(n), np.arange(0, n + 400, 400), rg(seed + 5).uniform(1 - koernig, 1, len(np.arange(0, n + 400, 400)))); x = x * k[:, None]
    p = (np.linspace(von, nach, n) + 1) * math.pi / 4; return x * h * np.stack([np.cos(p), np.sin(p)], 1) * 1.2
def wucht(d=1.3, f=44, seed=3): t = Z(d); return st(np.sin(2 * math.pi * (f * t + 30 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 4.2) * (1 - np.exp(-t * 260))) + rausch(d, 30, 160, seed) * np.exp(-t * 9)[:, None] * .35      # tiefer Schlag
def sog(d=.45, seed=4): n = int(d * sr); t = np.linspace(0, 1, n)[:, None]; return (rausch(d, 180, 900, seed) * (1 - t) + rausch(d, 700, 3200, seed + 1) * t * .7) * t ** 2.6 * np.minimum(1, (1 - t) * 22)                            # anschwellend
def metall(f0=310, seed=5, d=.7, hell=1.):                                 # Klappe, Riegel
    t = Z(d); g = rg(seed); x = sum(np.sin(2 * math.pi * f0 * q * t + g.uniform(0, 6)) * np.exp(-t * w) * a for q, w, a in ((1, 9, 1.), (2.39, 14, .7), (3.9, 19, .55 * hell), (6.1, 28, .4 * hell), (8.8, 40, .3 * hell), (.47, 12, .8))); x = x * (1 - np.exp(-t * 2500)); return st(x) + rausch(d, 900, 6000, seed) * np.exp(-t * 120)[:, None] * .8 + rausch(d, 60, 260, seed + 1) * np.exp(-t * 22)[:, None] * .9
def klick(seed=6, f=2300): t = Z(.05); return st(np.sin(2 * math.pi * f * t) * np.exp(-t * 190) + np.sin(2 * math.pi * f * .37 * t) * np.exp(-t * 120) * .8) + rausch(.05, 1500, 7000, seed) * np.exp(-t * 420)[:, None] * .5
def schaben(d=.13, seed=7):                                                # Schaber auf Stahl
    n = int(d * sr); t = np.arange(n) / sr; g = rg(seed); f = g.uniform(70, 120); s = 1 - .85 * ((t * f * (1 + .4 * t / d)) % 1); x = rausch(d, 1500, 5200, seed, 3) * s[:, None] + rausch(d, 420, 1300, seed + 1) * .5 * s[:, None]; return x * bogen(n, .3, .8) * st(np.ones(n), g.uniform(-.5, .5))
def rieseln(d=.9, seed=8, n=70):                                           # Erde, Farbsplitter
    g = rg(seed); x = np.zeros((int(d * sr), 2))
    for _ in range(n): l = int(g.uniform(.002, .009) * sr); a = int(min(g.gamma(1.6, .17), d - .02) * sr); q = band(g.normal(0, 1, l + 200), g.uniform(700, 2600), 7000)[:l] * np.hanning(l) * g.uniform(.1, 1); x[a:a + l] += st(q, g.uniform(-.9, .9))
    return x


# ------------------------------------------------------------------ Ablauf des Films
UMGEBUNG = [  # von, bis, Stueck, Pegel (dB zum Mittel), hoch, tief, Seite von/nach, Drehzahl
    (0, 4.35, 'fahrt', 1.5, 45, 6000, .5, -.1, None), (0, 6.6, 'kette', -5, 250, 4500, .4, -.2, None), (4.35, 6.7, 'laut', 0, 40, 1800, 0, 0, None), (6.3, 9.7, 'tief', -1, 40, 1400, -.3, .1, None), (9.3, 11.75, 'fahrt', 2, 45, 6000, -.7, .7, None),
    (11.3, 19.1, 'rollt', 0, 45, 3500, .2, -.1, None), (18.8, 25.8, 'tief', -4, 35, 420, 0, 0, lambda t: .9), (25.7, 31.7, 'fahrt', 2, 45, 5500, 0, 0, lambda t: 1.08 if t < 1.9 else max(.62, 1.08 - (t - 1.9) * .9)), (31.4, 34.4, 'rollt', 1, 45, 4500, .5, -.4, None),
    (34.1, 36.3, 'laut', -2, 40, 1300, 0, 0, None), (36.0, 38.5, 'tief', -8, 40, 700, 0, 0, None), (38.2, 44.6, 'fahrt', -2, 45, 3200, .1, -.1, lambda t: .95), (44.2, 47.9, 'kette', 0, 60, 4800, -.5, .4, None)]
GERAEUSCH = [  # Zeit, Klang, Spitze (dBFS)
    (4.02, lambda: platsch(1), -13), (4.13, lambda: platsch(4), -19), (4.48, lambda: wisch(.52, 420, 2600, 2, -.8, .8), -23), (8.36, lambda: wisch(.24, 260, 1500, 11, -.4, .4, .6), -22), (8.56, lambda: wisch(.24, 260, 1500, 12, .4, -.4, .6), -22), (8.86, lambda: wisch(.24, 240, 1300, 13, -.2, .2, .6), -23), (9.10, lambda: wisch(.24, 240, 1300, 14, -.4, .4, .6), -24),
    (13.20, lambda: sog(.42), -22), (13.60, lambda: wucht(1.3), -15), (21.78, lambda: klick(1), -27), (21.95, lambda: klick(2), -28), (22.12, lambda: klick(3), -28), (22.30, lambda: klick(4), -28), (22.50, lambda: klick(5), -27), (24.32, lambda: metall(520, 6, .35, .6), -24),
    (25.70, lambda: knall(1), -9), (25.72, lambda: wucht(1.6, 38, 9), -14), (31.52, lambda: metall(250, 7, .8), -16), (31.80, lambda: metall(330, 8, .5), -22), (34.06, lambda: schuss(2, 900), -13), (34.30, lambda: rieseln(1.0, 21), -26),
    *[(36.02 + .085 * k + .01 * (k % 3), (lambda k=k: schaben(.10 + .02 * (k % 3), 30 + k)), -22 - (k % 2) * 2) for k in range(9)], (36.75, lambda: rieseln(.7, 22, 40), -30), *[(38.17 + .145 * k, (lambda k=k: wisch(.30, 350, 2600, 40 + k, *((-.7, .7) if k % 2 == 0 else (.7, -.7)), .35)), -25) for k in range(5)]]
MUSIK = [(0., 48.6, 102.42)]                                               # von, bis, Beginn im Musikstueck


def lege(z, s, t, g=1.):
    i = int(round(t * sr)); a = max(0, -i); i = max(0, i); j = min(len(z), i + len(s) - a)
    if j > i: z[i:j] += s[a:a + j - i] * g


def misch(aus, bis=300., stimme=None):
    N = int(round(bis * sr)); v = lade(stimme or CH + 'balkenkreuz/musik/balkenkreuz_vo_de.mp3', 1)[:, 0]; v = sosfiltfilt(butter(2, 72, 'high', fs=sr, output='sos'), v).astype('f4'); A = np.zeros((N, 2)); lege(A, np.repeat(v[:, None], 2, 1), 0); A *= db(-15 - lufs(A))
    h = 480; e = np.sqrt(np.convolve(A[:, 0] ** 2, np.ones(h) / h, 'same')[::h]); akt = binary_closing(np.pad(e > db(-42), 200), np.ones(45))[200:-200]; z = akt.astype('f8'); y = np.zeros_like(z); q = 0.
    for i in range(len(z)): zi = z[min(len(z) - 1, i + 14)]; q += (zi - q) * (.11 if zi > q else .035); y[i] = q
    duck = np.interp(np.arange(N), np.arange(len(y)) * h, y)[:, None]                                            # 1 = Sprache
    M = np.zeros((N, 2))
    for a, b, o in MUSIK:
        d = min(b, bis) - a
        if d <= 0: continue
        m = lade(CH + 'stahlhelm/musik/stahlhelm_musik.mp3', 2, o, d + .05); e = np.sqrt(np.convolve((m ** 2).mean(1)[::480], np.ones(900) / 900, 'same') + 1e-9); g = np.clip((np.percentile(e, 60) / e) ** .45, .6, 3); m = m * np.interp(np.arange(len(m)), np.arange(len(g)) * 480, g)[:, None]; lege(M, m * huell(len(m), .02, 2.2), a)
    M = ff(M, 'equalizer=f=3200:t=q:w=0.8:g=-3,highpass=f=35')[:N]; M = np.pad(M, ((0, N - len(M)), (0, 0))); M = M * db(-15 - lufs(M)) * 10 ** ((-8 - 9 * duck) / 20)
    U = np.zeros((N, 2))
    for k, (a, b, n, p, hp, tp, s0, s1, gang) in enumerate(UMGEBUNG):
        if a >= bis: continue
        x = motor(n, b - a, hp, tp, gang, 10 + k); w = (np.linspace(s0, s1, len(x)) + 1) * math.pi / 4; lege(U, x * np.stack([np.cos(w), np.sin(w)], 1) * 2 ** .5 * huell(len(x), .25 if a else .02, .35) * db(p), a)
    U = ff(U, 'equalizer=f=1700:t=q:w=0.7:g=-5')[:N]; U = np.pad(U, ((0, N - len(U)), (0, 0))); U = U * db(-30.5 - lufs(U)) * 10 ** ((5 - 5 * duck) / 20); G = np.zeros((N, 2))
    for t, f, p in GERAEUSCH:
        if t < bis: lege(G, spitze(f(), p), t)
    G *= 10 ** (-3.5 * duck / 20); O = A + M + U + G; k = int(.35 * sr); O[-k:] *= np.cos(np.linspace(0, math.pi / 2, k))[:, None]
    sp = np.repeat(akt, h)[:N]; sp = np.pad(sp, (0, N - len(sp))); lo = duck[:, 0] < .35; print('Sprache %.1f | Musik darunter %.1f, in Pausen %.1f | Umgebung darunter %.1f | Geraeusche Spitze %.1f dBFS' % (lufs(A[sp]), lufs(M[sp]), lufs(M[lo & ~sp]) if (lo & ~sp).sum() > sr else 0, lufs(U[sp]), 20 * math.log10(np.abs(G).max() + 1e-9)))
    f_ = lambda x: band(band(x, 300, None, 3), None, 4000, 3); l = int(.12 * sr); w = lambda x: 20 * np.log10(np.sqrt((f_(x)[:N // l * l].reshape(-1, l * 2) ** 2).mean(1)) + 1e-9); a_, r_ = w(A), w(O - A); s_ = [(round(float(a_[i] - r_[i]), 1), round(i * .12, 2)) for i in range(len(a_)) if a_[i] > -34]; s_.sort(); print('Abstand Sprache zu allem anderen (300 bis 4000 Hz), knappste Stellen dB@s:', s_[:12], 'Median', s_[len(s_) // 2][0])
    for _ in range(2): O = O * db(-14 - lufs(O)); O = ff(O, f'aresample=192000,alimiter=limit={db(-1.7):.4f}:attack=4:release=60:level=0:latency=1,aresample={sr}')[:N]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', aus], input=O.astype('f4').tobytes(), check=True); r = ff(O, 'ebur128=peak=true', False); print('Ganzes', re.findall(r'I:\s+(-?[\d.]+)', r)[-1], 'LUFS, Spitze', re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1], 'dBTP,', len(O) / sr, 's')


if __name__ == '__main__': misch(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 300., sys.argv[3] if len(sys.argv) > 3 else None)
