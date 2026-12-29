"""Filmmotor 'Balkenkreuz'

Echte Filmaufnahmen und Fotos mit Tiefe: Kamerafahrt durch das Bild, Zeitlupe mit
Bewegungsfluss, Staub, Dunst, Licht, Filmlook.  Alles 1920x1080, 25 Bilder/s.
Bilder laufen als float32 BGR 0..1, Tiefenkarten 480x270 (1 = nah).
"""
import os, json, math, functools, cv2, numpy as np
from plan import MAT, BK, V, SP
W, H, F = 1920, 1080, 25
cv2.setNumThreads(int(os.environ.get('KERNE', '1')))
YY, XX = np.mgrid[0:H, 0:W].astype('f4')
QY, QX = np.mgrid[0:270, 0:480].astype('f4')
kl = lambda x, a=0., b=1.: max(a, min(b, x))
ss = lambda p: (lambda q: q * q * (3 - 2 * q))(kl(p))
s5 = lambda p: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(kl(p))
mix = lambda a, b, k: a + (b - a) * k
ramp = lambda t, a, b: ss((t - a) / (b - a))                      # 0 -> 1 zwischen a und b
puls = lambda t, a, b, c, d: ramp(t, a, b) * (1 - ramp(t, c, d))  # auf und wieder ab
SM = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))   # dasselbe fuer Felder
gross = lambda q, i=cv2.INTER_LINEAR: cv2.resize(q, (W, H), interpolation=i)
klein = lambda im, f: cv2.resize(im, (W // f, H // f), interpolation=cv2.INTER_AREA)


# ------------------------------------------------------------------ Rauschfelder
@functools.lru_cache(64)
def fbm(seed, w=960, h=540, grund=3, okt=6, dicht=1.9):
    r = np.random.default_rng(seed); s = 0
    for n in range(okt): s = s + cv2.resize(r.random((grund * 2 ** n + 1, int(grund * 1.78 * 2 ** n) + 1)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC) / dicht ** n
    s = cv2.normalize(s, None, 0, 1, cv2.NORM_MINMAX); return s


def kachel(seed, w, h, grund, okt=5, dicht=1.9):
    """Rauschen, das sich nahtlos wiederholt (zum Rollen)."""
    r = np.random.default_rng(seed); s = 0
    for n in range(okt):
        g = r.random((grund * 2 ** n, 2 * grund * 2 ** n)).astype('f4'); g = np.pad(g, 2, mode='wrap'); k = grund * 2 ** n
        x = (np.arange(w, dtype='f4') + .5) / w * 2 * k + 1.5; y = (np.arange(h, dtype='f4') + .5) / h * k + 1.5
        s = s + cv2.remap(g, *np.meshgrid(x, y), cv2.INTER_CUBIC) / dicht ** n
    return cv2.normalize(s, None, 0, 1, cv2.NORM_MINMAX)


@functools.lru_cache(8)
def wolke(seed): return kachel(seed, 1024, 512, 3, 7, 1.75)


def dunstfeld(t, seed=1, tempo=1., gr=1.):
    """Ziehender Rauch/Dunst 480x270, 0..1: zwei Lagen, gegeneinander verzerrt."""
    a, b, c = wolke(seed), wolke(seed + 7), wolke(seed + 13)
    vx, vy = cv2.remap(c, (QX * .9 * gr + t * 9 * tempo) % 1024, (QY * .9 * gr + t * 5 * tempo) % 512, 1, borderMode=cv2.BORDER_WRAP), cv2.remap(c, (QX * .9 * gr + 400 - t * 7 * tempo) % 1024, (QY * .9 * gr + 90) % 512, 1, borderMode=cv2.BORDER_WRAP)
    p = cv2.remap(a, (QX * 1.1 * gr + t * 26 * tempo + 120 * vx) % 1024, (QY * 1.3 * gr - t * 8 * tempo + 90 * vy) % 512, 1, borderMode=cv2.BORDER_WRAP)
    q = cv2.remap(b, (QX * 2. * gr + t * 44 * tempo + 160 * vy) % 1024, (QY * 2.2 * gr - t * 15 * tempo + 120 * vx) % 512, 1, borderMode=cv2.BORDER_WRAP)
    return cv2.GaussianBlur(p * .66 + q * .34, (0, 0), 1.2)


# ------------------------------------------------------------------ Bewegte Aufnahmen
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); DIS.setFinestScale(1)


class Klip:
    """Vorbereitete Einstellung; bild(u) mit u = Bildnummer (Bruchteile: Zwischenbild ueber den Bewegungsfluss)."""
    def __init__(s, sid):
        j = json.load(open(f'{V}/{sid}.json')); s.sid, s.n = sid, j['n']; s.c = cv2.VideoCapture(f'{V}/{sid}.mp4'); s.d = cv2.VideoCapture(f'{V}/{sid}_d.mp4'); s.pos = -9; s.mem = {}; s.fl = {}

    def roh(s, i):
        i = int(kl(i, 0, s.n - 1))
        if i not in s.mem:
            if i != s.pos + 1: s.c.set(1, i); s.d.set(1, i)
            ok, a = s.c.read(); ok2, d = s.d.read()
            if not ok:                                            # letzte Bilder: notfalls das vorige halten
                s.pos = -9; return s.roh(i - 1) if i else (np.zeros((H, W, 3), 'u1'), np.zeros((270, 480), 'f4'))
            s.pos = i; s.mem[i] = (a, d[..., 0].astype('f4') / 255)
            for k in sorted(s.mem)[:-5] if len(s.mem) > 5 else []: s.mem.pop(k)
        return s.mem[i]

    def fluss(s, a):
        """Bewegungsfluss vor und zurueck (halbe Groesse gerechnet) und Karte der Stellen, an denen er nicht traegt"""
        if a not in s.fl:
            g = [cv2.cvtColor(cv2.resize(s.roh(k)[0], (640, 360), interpolation=cv2.INTER_AREA), 6) for k in (a, a + 1)]; v, r = [cv2.GaussianBlur(DIS.calc(p, q, None), (0, 0), 1.2) for p, q in (g, g[::-1])]; x, y = np.meshgrid(np.arange(640, dtype='f4'), np.arange(360, dtype='f4'))
            e = np.maximum(np.hypot(*cv2.split(v + cv2.remap(r, x + v[..., 0], y + v[..., 1], 1, borderMode=1))), np.hypot(*cv2.split(r + cv2.remap(v, x + r[..., 0], y + r[..., 1], 1, borderMode=1)))); u = np.maximum(np.hypot(v[..., 0], v[..., 1]), np.hypot(r[..., 0], r[..., 1])); m = SM(e, .9 + .06 * u, 2.4 + .12 * u)
            m = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9))), (0, 0), 3); s.fl = {a: [cv2.resize(q, (W, H)) * 3 for q in (v, r)] + [cv2.resize(m.astype('f4'), (W, H))]}
        return s.fl[a]

    def bild(s, u):
        u = kl(u, 0, s.n - 1); a = int(u + 1e-4); f = u - a
        if f < .03 or a + 1 >= s.n: return s.roh(a)
        if f > .97: return s.roh(a + 1)
        (A, zA), (B, zB) = s.roh(a), s.roh(a + 1); v, r, m = s.fluss(a)
        P = cv2.remap(A, XX - v[..., 0] * f, YY - v[..., 1] * f, 1, borderMode=1); Q = cv2.remap(B, XX - r[..., 0] * (1 - f), YY - r[..., 1] * (1 - f), 1, borderMode=1); o = cv2.addWeighted(P, 1 - f, Q, f, 0)
        if m.max() > .05: m = m[..., None]; o = (o * (1 - m) + (A if f < .5 else B) * m + .5).astype('u1')      # wo der Fluss nicht traegt: naechstes echtes Bild
        return o, zA * (1 - f) + zB * f


class Fehlt:
    """Platzhalter, solange eine Aufnahme noch vorbereitet wird (nur fuer Pruefbilder)"""
    n = 9999

    def bild(s, u): return np.full((H, W, 3), 70, 'u1'), (QY / 270).astype('f4')


@functools.lru_cache(6)
def klip(sid): return Klip(sid) if os.path.exists(f'{V}/{sid}.json') else Fehlt()


def aufnahme(sid, t, tempo=None, ab=0.):
    """Einstellung zur Filmzeit t; Bildnummer aus der Schnittliste."""
    M = MAT[sid]; return klip(sid).bild(ab * 25 + (t - M['von'] + M['vorl']) * 25 * (tempo or M['tempo']))


# ------------------------------------------------------------------ Kamera
def kamera(im, z, u=.5, v=.5, s=1., par=0., fo=.35, tx=0., ty=0., dreh=0., mitz=False):
    """Blick ins Bild: u,v Mitte (0..1), s Vergroesserung, par Tiefenwirkung (Nahes waechst staerker), tx/ty Fahrt in Pixeln."""
    e = abs(dreh) * .6
    if z is not None: g = max(fo, 1 - fo); m = min(1 - par * fo, 1 + par * (1 - fo)); s = max(s, (1 + e) / m + 2 * abs(tx) * g / W, (1 + 2 * e) / m + 2 * abs(ty) * g / H); hw, hh = W / 2 / s / m + abs(tx) * g / s, H / 2 / s / m + abs(ty) * g / s    # nie ueber den Rand hinaus
    else: hw, hh = W / 2 / s, H / 2 / s
    cx = kl(u * W, hw * (1 + e), W - hw * (1 + e)) if hw * (1 + e) < W / 2 else W / 2; cy = kl(v * H, hh * (1 + 2 * e), H - hh * (1 + 2 * e)) if hh * (1 + 2 * e) < H / 2 else H / 2
    X, Y = QX * 4 + 1.5 - W / 2, QY * 4 + 1.5 - H / 2
    if dreh: c, q = math.cos(dreh), math.sin(dreh); X, Y = X * c - Y * q, X * q + Y * c
    X0, Y0 = cx + X / s, cy + Y / s; zz = None
    if z is not None and (par or tx or ty or mitz): zz = cv2.GaussianBlur(cv2.remap(z, X0 / 4 - .375, Y0 / 4 - .375, 1, borderMode=1), (0, 0), 2.2)
    if zz is not None and (par or tx or ty):
        k = 1 / (s * (1 + par * (zz - fo))); X0, Y0 = cx + X * k - tx * (zz - fo) / s, cy + Y * k - ty * (zz - fo) / s
    o = cv2.remap(im, gross(X0), gross(Y0), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    return (o, zz, Ort(X0, Y0)) if mitz == 2 else (o, zz) if mitz else o


class Ort:
    """Wo liegt ein Punkt der Aufnahme (Pixel) im fertigen Bild?  ort(x, y) -> (X, Y, Massstab)"""
    def __init__(s, X0, Y0): s.x, s.y = X0, Y0

    def __call__(s, x, y):
        i = int(np.argmin((s.x - x) ** 2 + (s.y - y) ** 2)); r, c = kl(i // 480, 1, 268), kl(i % 480, 1, 478); r, c = int(r), int(c)
        J = np.array([[(s.x[r, c + 1] - s.x[r, c - 1]) / 2, (s.x[r + 1, c] - s.x[r - 1, c]) / 2], [(s.y[r, c + 1] - s.y[r, c - 1]) / 2, (s.y[r + 1, c] - s.y[r - 1, c]) / 2]], 'f8')
        q = np.linalg.solve(J + np.eye(2) * 1e-6, [x - s.x[r, c], y - s.y[r, c]]); return (c + q[0]) * 4 + 1.5, (r + q[1]) * 4 + 1.5, 4 / math.sqrt(max(1e-6, abs(np.linalg.det(J))))


def zittern(t, k=1., seed=0):
    """Ruhige Handkamera: (dx, dy) in Pixeln, Drehung in rad."""
    s = lambda f, p: math.sin(6.2832 * f * t + p + seed)
    return k * (1.5 * s(.21, 0) + .9 * s(.53, 1.3) + .4 * s(1.31, 2.1)), k * (1.2 * s(.26, .7) + .8 * s(.61, 2.9) + .35 * s(1.57, .4)), k * .0006 * (s(.17, 2.2) + .5 * s(.47, .1))


def stoss(t, t0, st=16., dauer=.55, seed=0):
    """Erschuetterung ab t0: (dx, dy, Drehung)"""
    p = t - t0
    if p < 0 or p > dauer: return 0., 0., 0.
    a = st * (1 - p / dauer) ** 2; r = np.random.default_rng(int(seed * 1000 + round(p * 25))); x, y, d = r.uniform(-1, 1, 3); return a * x, a * y, a * d * .00035


def schieb(im, dx=0., dy=0., dreh=0., s=1.):
    if abs(dx) + abs(dy) < .02 and not dreh and s == 1.: return im
    c, q = s * math.cos(dreh), s * math.sin(dreh); return cv2.warpAffine(im, np.float32([[c, -q, W / 2 + dx - c * W / 2 + q * H / 2], [q, c, H / 2 + dy - q * W / 2 - c * H / 2]]), (W, H), flags=1, borderMode=cv2.BORDER_REFLECT_101)


def f32(im): return im.astype('f4') / 255 if im.dtype == np.uint8 else im


# ------------------------------------------------------------------ Unschaerfe, Licht
@functools.lru_cache(64)
def scheibe(r):
    n = 2 * int(math.ceil(r)) + 1; y, x = np.mgrid[:n, :n].astype('f4') - n // 2; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); return k / k.sum()


def linse(im, r):
    """Unschaerfe wie durch ein Objektiv: Lichter werden zu Scheiben. r in Pixeln (1080p)."""
    if r < .7: return im
    f = 1 if r < 3 else 2 if r < 9 else 4; q = im if f == 1 else klein(im, f); q = np.clip(q, 0, None) ** 2.4; q = cv2.filter2D(q, -1, scheibe(max(.6, r / f))); q = np.clip(q, 0, None) ** (1 / 2.4)
    return q if f == 1 else gross(q, cv2.INTER_CUBIC if f == 2 else cv2.INTER_LINEAR)


def linse_tiefe(im, z, fo, st, r=14):
    """Schaerfe liegt auf Tiefe fo; st = Staerke 0..1"""
    if st < .02: return im
    a, b = linse(im, r * .42), linse(im, r); m = gross(np.clip(np.abs(z - fo) * 2.6 - .12, 0, 1) * st)[..., None]
    return im * (1 - np.clip(m * 2, 0, 1)) + a * np.clip(m * 2, 0, 1) * (1 - np.clip(m * 2 - 1, 0, 1)) + b * np.clip(m * 2 - 1, 0, 1)


def wisch(im, laenge, winkel=0.):
    """Bewegungsunschaerfe in eine Richtung (Reissschwenk)."""
    if laenge < 3: return im
    f = 2 if laenge < 60 else 4; q = klein(im, f); n = max(3, int(laenge / f) | 1); k = np.zeros((n, n), 'f4'); c = n // 2; dx, dy = math.cos(winkel) * c, math.sin(winkel) * c
    cv2.line(k, (int(round(c - dx)), int(round(c - dy))), (int(round(c + dx)), int(round(c + dy))), 1., 1); w = np.hanning(n + 2)[1:-1].astype('f4')
    k *= np.outer(np.ones(n), w) if abs(math.cos(winkel)) > .7 else np.outer(w, np.ones(n)); return gross(cv2.filter2D(q, -1, k / k.sum(), borderType=cv2.BORDER_REFLECT))


def strahl(im, cx, cy, st, n=5, f=4):
    """Zoomunschaerfe vom Punkt (cx,cy) aus: st = Anteil"""
    q = klein(im, f); a = q.copy(); w, h = W // f, H // f
    for i in range(n): z = 1 + st * .035 * 2 ** i; a = (a + cv2.warpAffine(a, np.float32([[z, 0, cx / f * (1 - z)], [0, z, cy / f * (1 - z)]]), (w, h), borderMode=1)) * .5
    return gross(a)


def lichtbahnen(im, cx, cy, st=.35, ab=.62, farbe=(1., .97, .92)):
    """Lichtstrahlen aus hellen Stellen heraus"""
    q = klein(im, 4); q = np.clip(q.max(2) - ab, 0, .4); a = q
    for i in range(6): z = 1 + .03 * 2 ** i; a = (a + cv2.warpAffine(a, np.float32([[z, 0, cx / 4 * (1 - z)], [0, z, cy / 4 * (1 - z)]]), (W // 4, H // 4))) * .5
    return im + gross(cv2.GaussianBlur(a, (0, 0), 2))[..., None] * st * 3 * np.array(farbe, 'f4')


def dunst(im, z, t, st=.3, farbe=(.80, .80, .78), seed=1, tempo=1., nah=.0, unten=0.):
    """Ziehender Rauch, der mit der Entfernung dichter wird (Nahes bleibt frei)."""
    n = dunstfeld(t, seed, tempo); a = np.clip(1.15 - z - nah, 0, 1) ** 1.3 * SM(n, .28, .74)
    if unten: a = a * (1 - unten + unten * SM(QY / 270, .25, .95))
    a = gross(np.clip(a * st, 0, 1))[..., None]; return im * (1 - a) + np.array(farbe, 'f4') * a


def funken(im, t, seed=0, n=70, st=.5, farbe=(.92, .95, 1.), z=None, zug=(12, -7), gr=1.):
    """Schwebender Staub im Licht: kleine unscharfe Scheiben in drei Tiefen, additiv."""
    r = np.random.default_rng(seed); a = np.zeros((270, 480), 'f4'); p = r.random((n, 5))
    for x, y, e, ph, h in p:
        g = .35 + 1.5 * e; X = (x * 520 + zug[0] * g * t + 9 * math.sin(.5 * t + 6.28 * ph)) % 520 - 20; Y = (y * 310 + zug[1] * g * t + 6 * math.cos(.4 * t + 9 * ph)) % 310 - 20
        rad = (.55 + 2.6 * e ** 3) * gr; al = (.25 + .75 * h) * (.55 + .45 * math.sin(1.7 * t + 20 * ph)) / (1 + rad * .75)
        if z is not None and 0 <= X < 480 and 0 <= Y < 270 and z[int(Y), int(X)] > .25 + .8 * e: continue
        cv2.circle(a, (int(X * 16), int(Y * 16)), max(8, int(rad * 16)), float(al), -1, cv2.LINE_AA, 4)
    return im + gross(cv2.GaussianBlur(a, (0, 0), .7))[..., None] * st * np.array(farbe, 'f4')


# ------------------------------------------------------------------ Filmlook
STIL = {   # sat, Schatten-Ton (BGR), Licht-Ton (BGR), Kontrast, Helligkeit, Schleier
    'polen': (1.12, (1.05, 1.00, .955), (.955, .995, 1.02), .34, 1.02, .012),
    'befehl': (.88, (1.06, 1.00, .95), (.975, 1.0, 1.01), .34, 1.02, .010),
    'luft': (.86, (1.10, 1.01, .92), (1.00, 1.0, .99), .36, 1.02, .012),
    'ww1': (.0, (1.03, 1.00, .97), (.955, .99, 1.03), .30, 1.03, .020),
    'ww1farbe': (.74, (1.04, 1.00, .96), (.965, .995, 1.02), .32, 1.0, .015),
    'krieg': (.84, (1.09, 1.01, .93), (.985, 1.0, 1.0), .40, .99, .008),
    'winter': (.78, (1.11, 1.02, .91), (1.02, 1.0, .975), .38, 1.0, .012),
    'tunis': (.92, (1.03, 1.0, .965), (.95, .995, 1.025), .36, 1.02, .010),
    'heute': (.94, (1.04, 1.0, .97), (.99, 1.0, 1.0), .30, 1.0, .006),
    'schluss': (.80, (1.10, 1.01, .91), (.97, .995, 1.02), .36, .98, .012)}


def stil(name):
    if isinstance(name, str): return tuple(np.array(x, 'f4') for x in STIL[name])
    a, b, k = name; return tuple(x * (1 - k) + y * k for x, y in zip(stil(a), stil(b)))      # Uebergang zweier Stile


_r = np.random.default_rng(77)
def _korn():
    g = _r.normal(0, 1, (H + 128, W + 128)).astype('f4'); a = cv2.GaussianBlur(g, (0, 0), .75); b = cv2.GaussianBlur(_r.normal(0, 1, g.shape).astype('f4'), (0, 0), 1.7); a = a / a.std() * .78 + b / b.std() * .42; return a / a.std()
KORN = [_korn() for _ in range(3)]
_d2 = ((XX - W / 2) / (W * .5)) ** 2 + ((YY - H / 2) / (H * .5)) ** 2
VIG = (1 - .40 * SM(_d2, .45, 2.1)).astype('f4')


def look(im, name='polen', n=0, vig=1., korn=.022, glanz=.16, weich=.0):
    """Letzter Schritt: Lichthof, Tonkurve, geteilte Toenung, Vignette, Korn."""
    sat, sch, li, kon, hell, schl = stil(name); im = np.clip(im, 0, 3)
    q = klein(im, 4); y = q @ np.array((.114, .587, .299), 'f4'); hl = q * np.clip((y - .60) / .4, 0, 1.5)[..., None]
    b = cv2.GaussianBlur(hl, (0, 0), 5) * .55 + cv2.resize(cv2.GaussianBlur(cv2.resize(hl, (240, 135), interpolation=3), (0, 0), 9), (480, 270)) * .45
    im = im + gross(b) * float(glanz)
    if weich: im = im * (1 - weich) + gross(cv2.GaussianBlur(q, (0, 0), 2.4)) * weich
    Y = cv2.transform(im, np.array([[.114, .587, .299]], 'f4')); im = (Y[..., None] + (im - Y[..., None]) * float(sat)) * float(hell)
    x = im / (1 + .22 * np.maximum(im - .72, 0) * 2.2)                       # Lichter weich abrollen
    x = np.clip(x, 0, 1); x = x * (1 - float(kon)) + (x * x * (3 - 2 * x)) * float(kon)
    k = np.clip(Y, 0, 1)[..., None]; x = x * (sch * (1 - k) + li * k) + float(schl) * np.array((1.12, 1.0, .9), 'f4') * (1 - k)
    x = x * (1 - vig + vig * VIG)[..., None]
    a, b_ = (n * 37) % 128, (n * 59 + 17) % 128; g = KORN[n % 3][b_:b_ + H, a:a + W]; g = g[:, ::-1] if n // 3 % 2 else g; g = g[::-1] if n // 6 % 2 else g
    return x + (g * float(korn) * (.45 + 2.2 * k[..., 0] * (1 - k[..., 0])))[..., None]


def aus(im): return (np.clip(im, 0, 1) * 255 + .5).astype('u1')


# ------------------------------------------------------------------ Schrift
from PIL import Image, ImageDraw, ImageFont
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../fonts/saira-condensed-latin-%d-normal.woff')


@functools.lru_cache(128)
def wort(txt, px, wt=600, sperr=.06):
    """Schriftmaske (float 0..1) mit natuerlichen Proportionen; doppelt gerechnet, dann halbiert."""
    f = ImageFont.truetype(FT % wt, px * 2); sp = sperr * px * 2; xs = []; x = px
    for c in txt: xs.append(x); x += f.getlength(c) + sp
    im = Image.new('L', (int(x + px), px * 4), 0); d = ImageDraw.Draw(im)
    for c, a in zip(txt, xs): d.text((a, px * .6), c, 255, f)
    m = np.asarray(im).astype('f4') / 255; ys = np.flatnonzero(m.max(1) > .02); x_ = np.flatnonzero(m.max(0) > .02); m = m[max(0, ys[0] - 6):ys[-1] + 7, max(0, x_[0] - 6):x_[-1] + 7]
    return cv2.resize(m, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)


def lege(im, m, x, y, al=1., farbe=(1., 1., 1.), z=None, zt=1., schatten=.55, s=1., glut=0.):
    """Maske m mit linker oberer Ecke (x,y) auflegen; z/zt: Naeheres als zt verdeckt die Schrift."""
    if al <= .004: return im
    A = np.float32([[s, 0, x], [0, s, y]]); g = cv2.warpAffine(m, A, (W, H), flags=1 if s >= .8 else 3)
    if z is not None: g = g * (1 - gross(SM(z, zt - .05, zt + .05)))
    if schatten: sh = gross(cv2.GaussianBlur(klein(g, 4), (0, 0), 4)); im = im * (1 - (np.clip(sh * 1.5, 0, 1) * schatten * al)[..., None])
    if glut: im = im + gross(cv2.GaussianBlur(klein(g, 4), (0, 0), 7))[..., None] * glut * al * np.array(farbe, 'f4')
    g = (g * al)[..., None]; return im * (1 - g) + np.array(farbe, 'f4') * g


def zeile(im, t, a, e, txt, unter=None, x=118, y=850, px=74):
    """Ort/Zeit links unten: feiner Strich, Wort gleitet weich ein (als Ganzes), bleibt lesbar, geht."""
    al = puls(t, a, a + .55, e - .45, e)
    if al <= 0: return im
    dx = 26 * (1 - s5((t - a) / .9)); m = wort(txt, px); im = lege(im, m, x + dx, y, al)
    if unter: im = lege(im, wort(unter, int(px * .52), 500, .10), x + 2 + dx * 1.6, y + px * 1.02, al * .92, (.93, .93, .93))
    l = int(m.shape[0] + (px * .62 if unter else 0)); st = np.zeros((H, W), 'f4'); cv2.rectangle(st, (x - 26, int(y + l / 2 - l * .5 * s5((t - a) / .7))), (x - 22, int(y + l / 2 + l * .5 * s5((t - a) / .7))), 1., -1); return im * (1 - (st * al)[..., None]) + (st * al)[..., None]
