"""Ses miksi, ölçülü: python3 ton.py AUS.wav. Seviyeler SES_SEVIYELERI.md'den: ses -15 LUFS; konuşma altında müzik 17 LU aşağıda, uzun boşlukta 8 LU aşağıda; ortam 20 LU aşağıda; efektler kısa ve sesin altında; bütün -14 LUFS, tepe <= -1,5 dBTP."""
import sys, subprocess, re, numpy as np
from kurgu import S, ST, SON, EN, KG
from scipy.signal import butter, sosfiltfilt, sosfilt
from scipy.ndimage import binary_closing, gaussian_filter1d
sr = 48000; N = int(SON * sr); A = '../../../'
def load(f, c=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(c), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').reshape(-1, c).copy()
def ff(x, af, out=True):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-af', af, '-f', *(('f32le', '-') if out else ('null', '-'))], input=x.astype('f4').tobytes(), capture_output=True); return np.frombuffer(p.stdout, 'f4').reshape(-1, 2).copy() if out else p.stderr.decode()
def lufs(x): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ff(x, 'ebur128', False))[-1])
rng = np.random.default_rng(4); fl = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x, axis=0); rms = lambda x: np.sqrt((x ** 2).mean()); norm = lambda y: (y / np.abs(y).max()).astype('f4'); st = lambda y: np.repeat(y[:, None], 2, 1); db = lambda d: 10 ** (d / 20)
def put(d, s, t, g=1.):
    i = max(0, int(t * sr)); j = min(N, i + len(s))
    if j > i: d[i:j] += s[:j - i] * g
def hall(y, d=2.6, w=.45): n = int(d * sr); h = fl(rng.normal(0, 1, (n, 2)), 120, 3800) * np.exp(-np.arange(n) / sr * 5.2 / d)[:, None]; h /= np.sqrt((h ** 2).sum(0)); y = np.vstack([y, np.zeros((n, 2))]); L = 2 ** int(np.ceil(np.log2(len(y) + n))); return norm(y + w * np.fft.irfft(np.fft.rfft(y, L, 0) * np.fft.rfft(h, L, 0), L, 0)[:len(y)])
# --- ses
v = load(__import__('os').environ.get('STIMME', KG + '/stimme.wav'), 1)[:, 0]; v = sosfiltfilt(butter(2, 72, 'high', fs=sr, output='sos'), v); a = np.zeros((N, 2), 'f4'); put(a, st(v.astype('f4')), 0); a *= db(-15 - lufs(a))
H = 480; e = np.sqrt(np.convolve((a[:, 0] ** 2), np.ones(H) / H, 'same')[::H]); akt = e > db(-42); akt = binary_closing(np.pad(akt, 200), np.ones(85))[200:-200]   # .85 sn'den kısa nefesler konuşma sayılır
# müzik: konuşmadan .3 sn önce iner, konuşma bitince yavaşça (~1,2 sn) yükselir
z = akt.astype('f8'); y = np.zeros_like(z); q = 0.
for i in range(len(z)):
    zi = z[min(len(z) - 1, i + 30)]; q += (zi - q) * (.075 if zi > q else .013); y[i] = q
duck = np.interp(np.arange(N), np.arange(len(y)) * H, y)[:, None]
# --- müzik (kendi parçamız)
M = load(A + 'stahlhelm/musik/stahlhelm_musik.mp3')
def seviye(x): e = np.sqrt(np.convolve((x ** 2).mean(1)[::480], np.ones(900) / 900, 'same') + 1e-9); g = np.clip((np.percentile(e, 60) / e) ** .7, .55, 5); return x * np.interp(np.arange(len(x)), np.arange(len(g)) * 480, g)[:, None]
def yum(x, a, b): k = int(a * sr); x[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]; k = int(b * sr); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; return x
t2 = next(ST[j] for j, s in enumerate(S) if s[0] == 'Auch der Schnitt') - 1.; m = np.zeros((N, 2), 'f4'); a1 = seviye(M[int(63.9 * sr):int((63.9 + t2 + 5) * sr)]); a2 = seviye(M[int(191.6 * sr):int((191.6 + SON - t2) * sr)]); assert 63.9 + t2 + 5 < 178.6 and len(a2) / sr >= SON - t2 - .1
put(m, yum(a1 / rms(a1), .03, 5), 0); put(m, yum(a2 / rms(a2), 4.5, 3.2), t2); m = ff(m, 'equalizer=f=3200:t=q:w=0.8:g=-3,highpass=f=35')[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
m *= db(-15 - lufs(m)); mu = m * 10 ** ((-8 - 9 * duck) / 20)
# --- ortam: film ve arazi görüntülerinde çok hafif rüzgâr ve uzak motor uğultusu
def lfo(n, f): return np.interp(np.arange(n), np.linspace(0, n, max(4, int(n / sr * f))), rng.uniform(.45, 1, max(4, int(n / sr * f))))[:, None]
amb = np.zeros((N, 2), 'f4')
for j, s in enumerate(S):
    n = type(s[1]).__name__; bn = str(getattr(s[1], 'n', ''))
    if n in ('Film', 'Kareler') or bn[:3] in ('f01', 'f02', 'f05', 'f06', 'f07', 'f09', 'f15'):
        d = EN[j] - ST[j] + .5; k = int(d * sr); w = fl(rng.normal(0, 1, (k, 2)), 180, 750) * lfo(k, 1.2) * .5; t = np.arange(k) / sr; f = 31 + 2 * np.sin(t * 1.3); mo = fl(rng.normal(0, 1, (k, 2)), 40, 170) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(f) / sr))[:, None]; x = w + (mo * 2.2 if n == 'Film' or bn[:3] in ('f06', 'f15') else 0); put(amb, yum((x / rms(x)).astype('f4'), .25, .45), ST[j] - .05)
amb *= db(-35 - lufs(amb))
# --- efektler
def nabiz(d=3.2, f0=46): t = np.arange(int(d * sr)) / sr; return hall(st(np.sin(2 * np.pi * f0 * t) * np.minimum(t / .10, 1) * np.exp(-t * 1.7)), 3., .35)
def nefes(d=1.6, a=160, b=900): n = int(d * sr); return norm(fl(rng.normal(0, 1, (n, 2)), a, b) * (np.sin(np.linspace(0, np.pi, n)) ** 2.6)[:, None])
def uzak(d=5.): n = int(d * sr); t = np.arange(n) / sr; return hall(fl(rng.normal(0, 1, (n, 2)), 28, 150) * (np.minimum(t / .06, 1) * np.exp(-t * 1.3))[:, None], 3.4, .8)
def metal(): t = np.arange(int(1.6 * sr)) / sr; return hall(st(sum(g * np.sin(2 * np.pi * f * t + f) * np.exp(-t * k) for f, g, k in ((1240, 1, 9), (2170, .5, 13), (640, .6, 11)))), 2., .5)
def tropf(): t = np.arange(int(.35 * sr)) / sr; f = 420 + 520 * np.exp(-((t - .05) / .03) ** 2) + 900 * t; return hall(st(np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(t / .003, 1) * np.exp(-t * 26) + fl(rng.normal(0, 1, len(t)), 150, 900) * np.exp(-t * 45) * .5), 1.2, .25)
kagit = [norm(load(A + f'serie/teil02_sfx/{x}.mp3')) for x in ('turn1', 'slide1', 'turn2', 'slide2')]; fx = np.zeros((N, 2), 'f4'); nb = na = 0
for j, s in enumerate(S):
    n = type(s[1]).__name__; q = ST[j]; g = s[3]; ph = s[0]
    if g == 'b' and j: put(fx, nabiz(3.4, (44, 49, 41)[nb % 3]), q + .1, .20); nb += 1
    if n == 'Belge': put(fx, kagit[na % 4], q + .02, .085); na += 1
    if ph == 'und am Kragen zwei': put(fx, metal(), q + .35, .05); put(fx, nabiz(), q + .3, .16)
    if ph in ('Im Krieg sollen', 'An Verbrechen waren'): put(fx, uzak(), q + .15, .17)
    if n == 'Oel' and s[1].art == 'fall': put(fx, tropf(), q + .95, .13)
    if ph in ('Erstens der Kragen.', 'Zweitens der Adler.', 'Drittens die farbige'): put(fx, metal(), q + .15, .045)
    if g in 'sl': put(fx, nefes(1.7, 140, 620), q - .35, .03)
o = a + mu + amb + fx; k = int(2.2 * sr); o[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 1.2)[:, None]
sp = np.repeat(akt, H)[:N]; sp = np.pad(sp, (0, N - len(sp))); lo_ = duck[:, 0] < .35; print('konuşma %.1f LUFS | altında müzik %.1f | boşlukta müzik %.1f (%.0f sn) | ortam %.1f | efekt tepe %.1f dBFS' % (lufs(a[sp]), lufs(mu[sp]), lufs(mu[~sp & lo_]) if lo_.sum() > sr else 0, lo_.sum() / sr, lufs(amb), 20 * np.log10(np.abs(fx).max())))
for _ in range(2): o = o * db(-14 - lufs(o)); o = ff(o, f'aresample=192000,alimiter=limit={db(-1.7):.4f}:attack=4:release=60:level=0:latency=1,aresample={sr}')[:N]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[1]], input=o.astype('f4').tobytes()); r = ff(o, 'ebur128=peak=true', False); print('BÜTÜN', re.findall(r'I:\s+(-?[\d.]+)', r)[-1], 'LUFS, LRA', re.findall(r'LRA:\s+([\d.]+)', r)[-1], ', tepe', re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1], 'dBTP,', len(o) / sr, 'sn')
