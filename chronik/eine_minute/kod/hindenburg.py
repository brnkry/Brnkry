# Eine Minute vor ... | Folge 1 Hindenburg. Bild + Ton, 1080x1920, 30 fps.
# python3 hindenburg.py ARCH_MP4 AUDDIR(voice/amb/fire/tick .raw f32 48k mono) MUSIC_A MUSIC_B TW1 QB WORK OUT_MP4
import sys, os, json, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
ARCH, AUD, MUSA, MUSB, TW1, QB, WORK, OUT = sys.argv[1:9]
W, H, FPS, SR = 1080, 1920, 30, 48000
IV, RED, GR = (236, 232, 222), (178, 22, 34), (150, 148, 142)
os.makedirs(WORK, exist_ok=True)

# ---------- Zeitachse: Stimme mit Pausen nur in Stille ----------
CUTS = [(7.04, 1.475), (15.308, 1.475), (20.223, 1.475), (25.869, 1.475), (29.99, 1.475),
        (35.971, 1.475), (39.972, 1.475), (44.31, 1.475), (45.891, 2.0), (49.281, 3.12),
        (51.183, 1.2), (67.952, 0.8)]
def V(raw):
    return raw + sum(g for c, g in CUTS if c <= raw)
TS = 6.24                 # Zähler startet bei „Minute“
T0 = TS + 60              # Zähler 0 = „Dann steht das Heck in Flammen“
VOICE_LEN = 71.52
DUR = V(VOICE_LEN) + 1.6
NF = int(DUR * FPS)
print('Noch zehn ->', round(V(44.44), 2), '(soll', T0 - 10, ')  Dann ->', round(V(49.32), 2), '(soll', T0, ')  Dauer', round(DUR, 2))

# ---------- Einstellungen (Video-Start, Video-Ende, Quelle-Start, Zoom0, Zoom1, cx, cy) ----------
SH = [(0.0, 7.7, 197.7, 1.00, 1.10, .55, .45),
      (7.7, 10.7, 53.55, 1.00, 1.06, .45, .5),
      (10.7, 12.7, 195.75, 1.02, 1.08, .5, .5),
      (12.7, 17.8, 85.25, 1.10, 1.16, .70, .45),
      (17.8, 21.9, 202.55, 1.00, 1.07, .5, .5),
      (21.9, 24.6, 56.3, 1.04, 1.10, .5, .4),
      (24.6, 28.0, 114.75, 1.05, 1.12, .5, .5),
      (28.0, 31.6, 144.9, 1.00, 1.06, .5, .5),
      (31.6, 34.4, 107.42, 1.05, 1.12, .5, .45),
      (34.4, 37.2, 154.25, 1.00, 1.07, .5, .5),
      (37.2, 44.8, 63.66, 1.08, 1.16, .40, .45),
      (44.8, 49.4, 111.9, 1.00, 1.06, .5, .6),
      (49.4, 52.4, 90.4, 1.00, 1.06, .5, .6),
      (52.4, 56.3, 77.85, 1.00, 1.05, .5, .5),
      (56.3, 59.9, 124.1, 1.00, 1.07, .5, .55),
      (59.9, T0, 199.6, 1.10, 1.45, .60, .92),
      (T0, 82.0, 209.4, 1.00, 1.08, .5, .45),
      (82.0, 86.9, 246.55, 1.00, 1.06, .5, .5),
      (86.9, DUR + 0.1, 259.75, 1.00, 1.06, .5, .5)]
SRC_END = {197.7: 202.45, 53.55: 56.2, 195.75: 197.6, 85.25: 90.3, 202.55: 205.45, 56.3: 58.8, 114.75: 117.05,
           144.9: 147.25, 107.42: 109.2, 154.25: 156.25, 63.66: 71.4, 111.9: 114.7, 90.4: 93.2, 77.85: 85.15,
           124.1: 126.85, 199.6: 202.45, 209.4: 240.0, 246.55: 253.6, 259.75: 266.5}
def extract(k):
    v0, v1, s0 = SH[k][:3]; s1 = SRC_END[s0]
    n = int(np.ceil((v1 - v0) * FPS)) + 2
    sp = min(1.0, (s1 - s0) / (v1 - v0))
    p = f'{WORK}/sh{k:02d}.raw'
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s0), '-t', str(s1 - s0), '-i', ARCH,
                        '-vf', f'setpts=PTS/{sp:.4f},fps={FPS},format=gray', '-frames:v', str(n),
                        '-f', 'rawvideo', p], check=True)
    return p

# ---------- Texte ----------
def at(r): return V(r)
LAB = [  # (start, ende, [(text, größe, farbe)], y)
    (at(11.28), at(15.28) + 0.8, [('245 METER', 150, IV), ('FAST SO LANG WIE DIE TITANIC', 46, GR)], 1360),
    (at(16.16), at(20.20) + 0.6, [('12 STUNDEN', 130, IV), ('VERSPÄTET', 52, GR)], 1360),
    (at(20.96), at(25.86) + 0.6, [('97 MENSCHEN', 130, IV), ('AN BORD', 52, GR)], 1360),
    (at(32.64), at(35.95) + 0.6, [('WASSERSTOFF', 130, IV), ('STATT HELIUM', 52, GR)], 1360),
    (at(41.28), at(44.30) + 0.5, [('HERBERT MORRISON', 96, IV), ('RADIOREPORTER, WLS CHICAGO', 44, GR)], 1360),
    (at(55.40), at(59.20) + 0.4, [('36 TOTE', 150, IV), ('35 AN BORD, 1 AM BODEN', 46, GR)], 1340),
    (at(59.28), at(62.80) + 0.5, [('62 ÜBERLEBENDE', 120, IV)], 1340),
    (at(65.84), at(67.64) + 0.8, [('„OH, THE HUMANITY.“', 92, IV), ('HERBERT MORRISON', 44, GR)], 1340),
    (at(68.56), DUR + 1, [('DAS ENDE DER', 70, GR), ('PASSAGIERLUFTSCHIFFE', 92, IV)], 1340),
]
CARD = [('LAKEHURST, NEW JERSEY', 62, IV, 0.08, 1.36), ('6. MAI 1937', 110, IV, 1.44, 3.60),
        ('19:24 UHR', 62, GR, 3.72, 4.95)]
CARD_END = at(7.04) + 0.5

_f = {}
def F(s):
    if s not in _f: _f[s] = ImageFont.truetype(QB, s)
    return _f[s]
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def lines(d, items, y, a, rise=0):
    prev = None
    for txt, s, c in items:
        if prev: y += prev * 0.62 + s * 0.62
        col = tuple(int(v * a) for v in c)
        d.text((W / 2 + 3, y + 4 + rise), txt, font=F(s), fill=(0, 0, 0), anchor='mm')
        d.text((W / 2, y + rise), txt, font=F(s), fill=col, anchor='mm')
        prev = s

_cache = {}
def src_frame(k, i):
    p = extract(k)
    if k not in _cache:
        _cache.clear(); _cache[k] = np.fromfile(p, np.uint8).reshape(-1, 480, 640)
    a = _cache[k]; return a[min(i, len(a) - 1)]

YY = np.arange(H)[:, None].astype(np.float32); XX = np.arange(W)[None, :].astype(np.float32)
FADE = np.clip((YY - 540) / 300, 0, 1) ** 1.4
VIG = np.clip(1 - 0.45 * (((XX - W / 2) / (W * .75)) ** 2 + ((YY - 1150) / (H * .6)) ** 2), 0, 1)
TEXTSHADE = None

def frame(fi):
    t = fi / FPS
    k = max(j for j, s in enumerate(SH) if s[0] <= t)
    v0, v1, s0, z0, z1, cx, cy = SH[k]
    u = (t - v0) / (v1 - v0)
    g = src_frame(k, int((t - v0) * FPS)).astype(np.float32)
    z = z0 + (z1 - z0) * ease(u * 0.9 + 0.05)
    # Erschütterung beim Feuer
    sx = sy = 0
    if T0 <= t < T0 + 0.7:
        amp = 18 * (1 - (t - T0) / 0.7); rng = np.random.default_rng(fi); sx, sy = rng.integers(-amp, amp + 1, 2)
    hh = int(1380 * z); ww = int(640 * hh / 480)
    im = Image.fromarray(g.astype(np.uint8)).resize((ww, hh), Image.BILINEAR)
    x = int((ww - W) * cx) + sx; y = int((hh - 1380) * cy) + sy
    x = min(max(x, 0), ww - W); y = min(max(y, 0), hh - 1380)
    a = np.asarray(im.crop((x, y, x + W, y + 1380))).astype(np.float32)
    rng = np.random.default_rng(fi + 7)
    fl = 1 + rng.normal(0, 0.018)
    a = ((a - 118) * 1.12 + 112) * fl + rng.normal(0, 7, a.shape)
    can = np.zeros((H, W), np.float32); can[540:] = a
    can *= FADE * VIG
    # Abdunkelung hinter Text
    act = [l for l in LAB if l[0] - 0.05 <= t <= l[1]]
    if (t < CARD_END) or act:
        yc = 1300 if t < CARD_END else act[0][3] + 40
        m = np.clip(1 - np.abs(YY - yc) / 330, 0, 1) ** 1.5 * 0.65
        can *= (1 - m)
    # Weißblitz bei 0
    if T0 <= t < T0 + 0.12: can = can * 0.3 + 255 * 0.7
    rgb = np.stack([can, can * 0.985, can * 0.95], -1)
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # Zähler
    s = 60 if t < TS else max(0, 60 - int(np.floor(t - TS)))
    red = s <= 10 and t >= TS
    col = RED if red else IV
    ph = (t - TS) % 1 if TS <= t < T0 else 1
    sc = 1 + 0.05 * (1 - ease(ph / 0.25)) if TS + 1 <= t < T0 + 0.25 else 1
    d.text((W / 2, 150), 'EINE MINUTE VOR', font=F(38), fill=GR, anchor='mm')
    txt = '01:00' if s == 60 else f'00:{s:02d}'
    d.text((W / 2, 300), txt, font=F(int(210 * sc)), fill=col, anchor='mm')
    x0, x1, yb = 150, 930, 440
    for i in range(60):
        xx = x0 + (x1 - x0) * i / 59; big = i % 10 == 0
        if i < s - 1 or (i == s - 1 and t < TS): c = col
        elif i == s - 1:
            q = 1 - ease((ph - 0.6) / 0.4); c = tuple(int(60 + (cc - 60) * q) for cc in col)
        else: c = (60, 60, 60)
        hgt = 14 if big else 8
        d.line([(xx, yb - hgt), (xx, yb + hgt)], fill=c, width=4 if big else 3)
    # Schreibmaschinen-Tafel
    if t < CARD_END:
        a_ = 1 - ease((t - (CARD_END - 0.5)) / 0.5)
        y = 1230; prev = None; cur = None
        for txt, sz, c, ta, tb in CARD:
            if prev: y += prev * 0.62 + sz * 0.62
            n = int(len(txt) * min(max((t - ta) / (tb - ta), 0), 1))
            if n > 0:
                part = txt[:n]
                L = d.textlength(txt, font=F(sz)); x0_ = W / 2 - L / 2
                d.text((x0_ + 3, y + 4), part, font=F(sz), fill=(0, 0, 0), anchor='lm')
                d.text((x0_, y), part, font=F(sz), fill=tuple(int(v * a_) for v in c), anchor='lm')
                if n < len(txt) or (ta <= t): cur = (x0_ + d.textlength(part, font=F(sz)) + 10, y, sz)
            prev = sz
        if cur and int(t * 2.2) % 2 == 0 and a_ > 0.5:
            d.rectangle([cur[0], cur[1] - cur[2] * 0.35, cur[0] + 10, cur[1] + cur[2] * 0.35], fill=IV)
    # Faktentexte
    for t1, t2, items, y in act:
        a_ = ease((t - t1) / 0.22) * (1 - ease((t - (t2 - 0.3)) / 0.3))
        lines(d, items, y, a_, rise=int(14 * (1 - ease((t - t1) / 0.3))))
    return np.asarray(img)

def render_chunk(args):
    c, f0, f1 = args
    p = f'{WORK}/part{c:02d}.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        pr.stdin.write(frame(fi).tobytes())
    pr.stdin.close(); pr.wait()
    return p

# ---------- Ton ----------
def audio():
    N = int(DUR * SR)
    def put(dst, src, t, g=1.0):
        i = int(round(t * SR)); j = min(len(dst), i + len(src))
        if j > i: dst[i:j] += src[:j - i] * g
    v = np.fromfile(f'{AUD}/voice.raw', np.float32); v = v / np.abs(v).max() * 0.89
    voice = np.zeros(N, np.float32); prev = 0.0; f = int(0.01 * SR)
    for c, gap in CUTS + [(VOICE_LEN, 0)]:
        seg = v[int(prev * SR):int(c * SR)].copy()
        if prev > 0: seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        put(voice, seg, V(prev) if prev > 0 else 0.0); prev = c
    # Musik: Intro-Steigerung, endet genau bei 0 (Steigerungsende im Langvideo: 114.2)
    ma = np.fromfile(MUSA, np.float32).reshape(-1, 2); mb = np.fromfile(MUSB, np.float32).reshape(-1, 2)
    off = 114.2 - T0
    mus = np.zeros((N, 2), np.float32)
    i0 = int(off * SR); n0 = int(T0 * SR); mus[:n0] = ma[i0:i0 + n0] + mb[i0:i0 + n0]
    fc = int(0.02 * SR); mus[n0 - fc:n0] *= np.linspace(1, 0, fc)[:, None]
    # nach dem Feuer: ruhige Fortsetzung leise, später
    p0 = T0 + 5.0; j0 = int(p0 * SR); src0 = int(120.0 * SR); n1 = N - j0
    tail = mb[src0:src0 + n1].copy(); fi_ = int(3.0 * SR); tail[:fi_] *= np.linspace(0, 1, fi_)[:, None]
    fo = int(2.5 * SR); tail[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mus[j0:j0 + len(tail)] += tail * 0.55
    # Ducking unter der Stimme
    def mavg(x, n):
        c = np.cumsum(np.concatenate([np.zeros(n // 2 + 1), x, np.zeros(n)]).astype(np.float64))
        return ((c[n:n + len(x)] - c[:len(x)]) / n).astype(np.float32)
    env = np.sqrt(mavg(voice ** 2, int(0.05 * SR)))
    env = mavg(env, int(0.25 * SR))
    duck = 1 - 0.55 * np.clip(env / 0.08, 0, 1)
    vr = np.sqrt((voice[voice != 0] ** 2).mean()); mr = np.sqrt((mus[:n0] ** 2).mean())
    mus *= (vr / mr) * 10 ** (-9 / 20); mus *= duck[:, None]
    # Geräusche
    fx = np.zeros(N, np.float32)
    amb = np.fromfile(f'{AUD}/amb.raw', np.float32); amb /= np.abs(amb).max()
    A = np.zeros(N, np.float32); pos = 0; xf = int(1.0 * SR)
    while pos < N:
        seg = amb.copy(); seg[:xf] *= np.linspace(0, 1, xf); seg[-xf:] *= np.linspace(1, 0, xf)
        put(A, seg, pos / SR); pos += len(amb) - xf
    A[int(T0 * SR):] *= 0.5
    fx += A * 0.10
    tk = np.fromfile(f'{AUD}/tick.raw', np.float32); st = int(np.argmax(np.abs(tk) > 0.02 * np.abs(tk).max()))
    tk = tk[max(0, st - 48):]; tk /= np.abs(tk).max()
    for k_ in range(1, 60):
        tt = TS + k_; put(fx, tk, tt - 0.002, 0.20 if 60 - k_ > 10 else 0.34)
    fire = np.fromfile(f'{AUD}/fire.raw', np.float32); st = int(np.argmax(np.abs(fire) > 0.05 * np.abs(fire).max()))
    fire = fire[max(0, st - 240):]; fire /= np.abs(fire).max()
    put(fx, fire, T0 - 0.005, 0.85)
    # Schreibmaschine für die Tafel
    tw = np.fromfile(TW1, np.float32); hits = []
    for o in [0.03, 0.155, 0.29, 0.415, 0.58, 0.71, 0.845, 0.97, 1.07, 1.185]:
        h = tw[int((o - .006) * SR):int((o + .085) * SR)].copy(); h[-1200:] *= np.linspace(1, 0, 1200); hits.append(h / np.abs(h).max())
    rng = np.random.default_rng(3)
    for txt, sz, c, ta, tb in CARD:
        for ci, ch in enumerate(txt):
            if ch == ' ': continue
            put(fx, hits[rng.integers(len(hits))], ta + (tb - ta) * (ci + 1) / len(txt) - 0.01, 0.07 * rng.uniform(.75, 1))
    mix = voice[:, None] + mus + fx[:, None]
    mix.astype(np.float32).tofile(f'{WORK}/mix.raw')

if __name__ == '__main__':
    audio()
    for k in range(len(SH)): extract(k)
    nc = os.cpu_count(); per = int(np.ceil(NF / nc))
    with Pool(nc) as p:
        parts = p.map(render_chunk, [(c, c * per, min(NF, (c + 1) * per)) for c in range(nc)])
    with open(f'{WORK}/list.txt', 'w') as fl:
        for q in parts: fl.write(f"file '{os.path.abspath(q)}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/list.txt',
                    '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{WORK}/mix.raw',
                    '-c:v', 'libx264', '-preset', 'medium', '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M',
                    '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '256k',
                    '-ar', '48000', '-movflags', '+faststart', '-shortest', OUT], check=True)
    print('fertig', OUT)
