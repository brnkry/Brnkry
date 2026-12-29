"""Uebergaenge des Balkenkreuz-Films.

Jede Funktion bekommt (A, B, p, x): A/B float-Bilder 0..1, p 0..1, x = dict mit
zA, zB (Tiefen 480x270), t (Filmzeit), seed und besonderen Angaben.
"""
import os, math, functools, cv2, numpy as np
from motor import *

HX, HY = np.meshgrid(np.arange(960, dtype='f4'), np.arange(540, dtype='f4'))
TEX = SP + 'bk3d/tex/brown_mud_03/'


# ================================================================== Schlamm
@functools.lru_cache(1)
def erde():
    """Echte Schlammoberflaeche (CC0): Hoehe, Farbe, Glaette, auf Bildgroesse."""
    l = lambda n, f: cv2.resize(cv2.imread(TEX + n, f), (1920, 1920), interpolation=cv2.INTER_AREA)[300:300 + H]
    d = l('disp.png', cv2.IMREAD_UNCHANGED).astype('f4'); d = d if d.ndim == 2 else d[..., 0]; d = (d - d.min()) / (d.max() - d.min())
    f = (l('diff.jpg', cv2.IMREAD_COLOR).astype('f4') / 255) ** 1.0; g = f.mean(2, keepdims=True); f = g + (f - g) * .55; r = l('rough.jpg', 0).astype('f4') / 255; return d, f, r


def klecks(seed, cx, cy, r, finger=16, tropfen=90, w=960, h=540):
    """Feld eines Schlammspritzers (halbe Aufloesung): >0 innen; mit steigender Schwelle breitet er sich aus."""
    g = np.random.default_rng(seed); v1, v2 = fbm(seed + 50, w, h, 9, 5, 1.6) - .5, fbm(seed + 51, w, h, 9, 5, 1.6) - .5; x, y = HX[:h, :w] - cx / 2 + 70 * v1, HY[:h, :w] - cy / 2 + 70 * v2; ph = np.arctan2(y, x); rh = np.hypot(x, y) + 1e-3; r = r / 2
    n = 1440; a = np.linspace(-math.pi, math.pi, n, endpoint=False); R = np.full(n, .62)
    for k in range(2, 9): R += g.normal(0, .20 / k) * np.cos(k * a + g.uniform(0, 6.28))
    for _ in range(finger): w0 = g.uniform(.022, .060); d = np.angle(np.exp(1j * (a - g.uniform(-math.pi, math.pi)))); R += g.uniform(.10, .62) * np.exp(-np.abs(d / w0) ** 1.4)
    f = 1 - rh / (r * cv2.remap(np.tile(np.clip(R, .35, None).astype('f4'), 3)[None], (ph + math.pi) / (2 * math.pi) * n + n, np.zeros_like(ph), 1)); f = f + .22 * v1
    x, y = HX[:h, :w] - cx / 2 + 16 * v1, HY[:h, :w] - cy / 2 + 16 * v2
    for _ in range(tropfen):                                                # Tropfen, in Flugrichtung gestreckt
        t = g.uniform(-math.pi, math.pi); q = r * (0.72 + g.gamma(1.5, .48)); s = r * np.clip(g.lognormal(-3.9, .75), .006, .085); dx, dy = x - q * math.cos(t), y - q * math.sin(t); u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
        l = 1 + 2.4 * g.random() ** 2; k = (np.abs(u) < s * l * 1.4) & (np.abs(v) < s * 1.4)
        if k.any(): f[k] = np.maximum(f[k], (1 - np.hypot(u[k] / (s * l), v[k] / s)) * .5)
    return f.astype('f4')


def schlamm_bild(im, f, dicke=1., film=.42, nass=1., licht=1., rolle=(0, 0)):
    """Schlammschicht mit Feld f (halbe Groesse) ueber das Bild legen: Hoehe, Licht, Glanz, Schmutzwasser am Rand."""
    d, fa, ro = erde()
    if rolle[0] or rolle[1]: d, fa, ro = [np.roll(q, rolle, (0, 1)) for q in (d, fa, ro)]
    F_ = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC) + (d - .5) * .12; m = SM(F_, 0., .04)
    m2 = klein(m, 2); hh = gross(cv2.GaussianBlur(m2, (0, 0), 1.6)) * 7 + gross(cv2.GaussianBlur(m2, (0, 0), 7)) * 16 + gross(cv2.GaussianBlur(cv2.resize(m2, (480, 270)), (0, 0), 10)) * 26; hh = hh * dicke + d * 52 * SM(F_, .0, .22)
    gx, gy = cv2.Sobel(hh, 5, 1, 0, ksize=3) / 8, cv2.Sobel(hh, 5, 0, 1, ksize=3) / 8; n = 1 / np.sqrt(gx * gx + gy * gy + 1.0); nx, ny = -gx * n, -gy * n
    dif = np.clip(nx * -.50 + ny * -.62 + n * .60, 0, 1); sp = np.clip(nx * -.28 + ny * -.40 + n * .87, 0, 1); glz = (sp ** 110 * .50 + sp ** 16 * .055) * nass * np.clip(1.3 - ro, .3, 1); kante = SM(F_, 0, .03) * (1 - SM(F_, .03, .14))
    c = fa * (.34 + 1.25 * dif)[..., None] * (1 - .30 * kante)[..., None] * licht * np.array((.80, .92, 1.02), 'f4') + glz[..., None] * np.array((.92, .96, 1.), 'f4') * licht
    a = SM(F_, -.26, .0) * film * (.25 + .75 * gross(fbm(5, 960, 540, 14, 4)))                    # duennes Schmutzwasser
    im = im * (1 - a[..., None]) + im * a[..., None] * np.array((.30, .40, .50), 'f4') + np.array((.04, .058, .075), 'f4') * a[..., None]
    sch = gross(cv2.GaussianBlur(klein(m, 4), (0, 0), 3.)); im = im * (1 - (.38 * sch * (1 - m))[..., None]); return im * (1 - m[..., None]) + c * m[..., None]


@functools.lru_cache(4)
def wurf(seed, cx, cy):
    """Folge von Treffern: (Feld, Zeitpunkt)"""
    g = np.random.default_rng(seed); L = [(klecks(seed, cx, cy, 560, 20, 130), 0.), (klecks(seed + 1, cx + 520, cy - 250, 520, 16, 80), .08), (klecks(seed + 2, cx - 560, cy + 210, 600, 16, 80), .13), (klecks(seed + 3, cx + 420, cy + 330, 620, 12, 50), .20),
         (klecks(seed + 4, cx - 480, cy - 330, 640, 12, 50), .25), (klecks(seed + 5, W * .93, H * .55, 700, 7, 30), .30), (klecks(seed + 6, W * .10, H * .60, 700, 7, 30), .33), (klecks(seed + 7, W * .5, H * .06, 760, 7, 20), .36), (klecks(seed + 8, W * .55, H * .95, 760, 7, 20), .38), (klecks(seed + 9, W * .97, H * .06, 640, 9, 20), .31), (klecks(seed + 10, W * .03, H * .04, 560, 9, 20), .29)]
    return L


def schlammfeld(q, seed, cx, cy, voll=True):
    """Gesamtfeld q Sekunden nach dem ersten Treffer"""
    f = np.full((540, 960), -1., 'f4')
    for k, (g, t0) in enumerate(wurf(seed, cx, cy)):
        if q < t0 or (not voll and k > 0): continue
        a = (q - t0) / .12; e = 1 - (1 - kl(a)) ** 3; f = np.maximum(f, g - .75 * (1 - e) + (.42 * ss((q - t0 - .05) / .30) if voll else 0.))
    return f


def schlamm(A, B, p, x):
    """Schlamm fliegt auf die Linse, ein Wisch macht sie frei: dahinter die naechste Aufnahme."""
    s = x['dauer'] * p; cx, cy = x.get('c', (W / 2, H / 2)); zu = .44; f = schlammfeld(s, x['seed'], cx, cy)
    if s < zu: k = stoss(s, 0, 9, .3, x['seed']); return schlamm_bild(schieb(A, *k, 1.01) if s < .3 else A, f)
    q = (s - zu) / max(.2, x['dauer'] - zu)                                 # Wisch im Bogen von links nach rechts
    px, py = W * .46, H * 1.75; ph = np.degrees(np.arctan2(HX * 2 - px, py - HY * 2)); rh = np.hypot(HX * 2 - px, HY * 2 - py)
    st = cv2.remap(fbm(31, 960, 540, 3, 6, 1.35)[270:271], (rh * .62) % 959, np.zeros_like(rh), 1); fr = -62 + 128 * s5(kl(q * 1.22)); d = fr - ph + (st - .5) * 5.   # Schlieren laufen am Bogen entlang
    frei = SM(d, 0, 2.2); f = f - 2.2 * frei + .35 * np.exp(-((d + 1.6) / 1.5) ** 2)
    rest = np.clip(frei * SM(st, .50, .72) * (1 - ss(q * 1.05)) * .75, 0, 1)
    m = gross(frei)[..., None]; im = A * (1 - m) + (B * (1 - gross(rest)[..., None] * .72) + gross(rest)[..., None] * np.array((.045, .06, .075), 'f4')) * m
    return schlamm_bild(im, f, film=.45 * (1 - ss(q * 1.1)))


# ================================================================== Formen
def kreuzfeld(X, Y, l=1., b=.32):
    """Abstand zum geraden Kreuz (Armlaenge l, halbe Balkenbreite b/2...): <0 innen"""
    ax, ay = np.abs(X), np.abs(Y); return np.minimum(np.maximum(ax - l, ay - b), np.maximum(ax - b, ay - l))


def kreuz(A, B, p, x):
    """Flug durch das Kreuz: Kamera stuerzt auf das Kreuz zu, im Kreuz oeffnet sich die naechste Szene."""
    cx, cy = x['c']; g0 = x.get('g', 60); dr = x.get('dreh', 0.); e = kl(p) ** 1.7; s = (4200 / g0) ** e; ex, ey = mix(cx, W / 2, ss(p * 1.3)), mix(cy, H / 2, ss(p * 1.3))
    a = cv2.warpAffine(A, np.float32([[s, 0, ex - s * cx], [0, s, ey - s * cy]]), (W, H), flags=1, borderMode=1); a = mix(a, strahl(a, ex, ey, 1.3 * e), min(.85, 1.1 * e)) if e > .04 else a
    c, q = math.cos(dr), math.sin(dr); X, Y = ((XX - ex) * c + (YY - ey) * q) / (g0 * s), (-(XX - ex) * q + (YY - ey) * c) / (g0 * s); f = kreuzfeld(X, Y, 1., x.get('balken', .30)) * g0 * s
    m = SM(-f, 0, 2 + 3 * e) * ss((p - .10) / .22); b = schieb(B, s=1.28 - .28 * (1 - (1 - kl(p)) ** 2.2)); rand = np.exp(-(np.clip(f, 0, None) / (5 + 26 * e)) ** 1.3) * (1 - m) * ss((p - .08) / .2) * (1 - .6 * ss((p - .75) / .25))
    sch = np.exp(-(np.clip(-f, 0, None) / (10 + 70 * e)) ** 1.2) * .55 * (1 - ss((p - .55) / .4)); b = b * (1 - sch[..., None])      # Tiefe der Wandung
    o = a * (1 - m[..., None]) + b * m[..., None]; return o + rand[..., None] * np.array((.90, .94, 1.), 'f4') * .8


def null(A, B, p, x):
    """Sturz durch eine Oeffnung (Ziffer 0, Luke, Rohr): c Mitte, g halbe Breite, v Hoehe/Breite, dreh"""
    cx, cy = x['c']; g0 = x['g']; v = x.get('v', 1.7); dr = x.get('dreh', 0.); e = kl(p) ** 1.6; s = (2600 / g0) ** e; ex, ey = mix(cx, W / 2, ss(p * 1.25)), mix(cy, H / 2, ss(p * 1.25))
    a = cv2.warpAffine(A, np.float32([[s, 0, ex - s * cx], [0, s, ey - s * cy]]), (W, H), flags=1, borderMode=1); a = mix(a, strahl(a, ex, ey, 1.2 * e), min(.8, e)) if e > .04 else a
    c, q = math.cos(dr), math.sin(dr); X, Y = ((XX - ex) * c + (YY - ey) * q) / (g0 * s), (-(XX - ex) * q + (YY - ey) * c) / (g0 * s * v); f = ((np.abs(X) ** 2.6 + np.abs(Y) ** 2.6) ** (1 / 2.6) - 1) * g0 * s
    m = SM(-f, 0, 2 + 4 * e) * ss((p - .06) / .2); b = schieb(B, s=1.30 - .30 * (1 - (1 - kl(p)) ** 2.2)); sch = np.exp(-(np.clip(-f, 0, None) / (12 + 80 * e)) ** 1.1) * .7 * (1 - ss((p - .55) / .4))
    return a * (1 - m[..., None]) + b * (1 - sch[..., None]) * m[..., None]


# ================================================================== Rauch, Staub, Licht
@functools.lru_cache(2)
def platte(sid): return klip(sid)


def rauch(A, B, p, x):
    """Echter Rauch (Aufnahme) rollt durchs Bild und gibt die naechste Szene frei."""
    P = platte('s76'); im, _ = P.bild(4 + p * (min(P.n, 100) - 8)); im = im[:, ::-1] if x['seed'] % 2 else im; y = cv2.GaussianBlur(cv2.cvtColor(klein(im, 4), 6), (0, 0), 3).astype('f4') / 255
    n = dunstfeld(x['t'] * 2.2, 3 + x['seed'] % 5, 3.2); q = QX / 480 if x['seed'] % 2 == 0 else 1 - QX / 480; w = q * .62 + n * .52 + (1 - y) * .10; w = (w - .12) / 1.0
    r = 1.30 * p - .15; m = SM(r * 1.05 - w, -.05, .16); k = np.exp(-((r - w - .02) / .20) ** 2) * math.sin(math.pi * kl(p)) ** .45; k = np.clip(k * (.55 + .8 * n), 0, 1) * .96
    ra = (.17 + .62 * n * (1 - .35 * (1 - y)))[..., None] * np.array((.98, 1., .99), 'f4'); m, k = gross(m)[..., None], gross(cv2.GaussianBlur(k, (0, 0), 1.5))[..., None]
    a, b = schieb(A, s=1 + .05 * ss(p)), schieb(B, s=1.06 - .06 * ss(p)); o = a * (1 - m) + b * m; return o * (1 - k) + gross(ra.astype('f4')) * k


def staub(A, B, p, x):
    """Staubwolke schiesst von unten hoch, faellt in der naechsten Szene wieder zusammen."""
    n = dunstfeld(x['t'] * 1.6 + x['seed'], 2 + x['seed'] % 4, 4., 1.3); h = 1 - QY / 270; auf = 1 - (1 - kl(p / .46)) ** 2.4; ab = ss((p - .46) / .54)
    d = np.clip((auf * 1.75 - h * 1.15 - (1 - n) * .55) * 3.2, 0, 1) * (1 - np.clip(ab * 1.9 - n * .9, 0, 1)); d = gross(cv2.GaussianBlur(d, (0, 0), 1.6))[..., None]
    f = np.array(x.get('farbe', (.50, .56, .60)), 'f4'); c = gross(.42 + .75 * n)[..., None] * f; o = A if p < .46 else B; k = stoss(p, 0, x.get('st', 7), .5, x['seed']); return schieb(o, *k, 1.01) * (1 - d) + c * d


def blitz(A, B, p, x):
    """Einschlag: Lichtblitz und Erschuetterung, die naechste Szene steht im Nachglimmen."""
    q = p * x['dauer']; k = stoss(q, 0, x.get('st', 22), .55, x['seed']); im = A if q < .04 else B; im = schieb(im, *k, 1.03)
    if q > .04: im = mix(im, strahl(im, W / 2, H / 2, 1.1), .75 * math.exp(-(q - .04) * 7))
    g = 1.5 * math.exp(-max(0, q - .04) * 8.5) if q > .02 else .55; return im * (1 + 1.6 * g) + g * np.array((.86, .94, 1.), 'f4') * .72


def flamme(A, B, p, x):
    """Lichteinfall wie am Rollenende: Bild brennt weiss aus und kehrt zurueck."""
    n = gross(dunstfeld(x['t'] * 3, 6, 5., .7)); q = XX / W if x['seed'] % 2 else 1 - XX / W; e = math.sin(math.pi * kl(p)) ** 1.3; g = SM(e * 1.7 - q * .75 - (1 - n) * .55, 0, .75)[..., None]; im = mix(A, B, ss((p - .36) / .28))
    return im * (1 + .8 * g) + g * np.array((.90, .95, 1.), 'f4') * 1.1


def reiss(A, B, p, x):
    """Reissschwenk: beide Bilder in einer schnellen Bewegung"""
    r = x.get('richtung', 1); e = s5(p); v = math.sin(math.pi * kl(p)) ** 1.5; hoch = x.get('hoch'); L = H if hoch else W; d = e * L * 1.0; w = math.pi / 2 if hoch else 0.
    def zug(im, o): return cv2.warpAffine(im, np.float32([[1, 0, 0 if hoch else o], [0, 1, o if hoch else 0]]), (W, H), flags=1, borderMode=cv2.BORDER_REFLECT_101)
    a, b = zug(A, -r * d), zug(B, r * (L - d)); g = YY if hoch else XX; m = SM((g if r > 0 else L - g) - (L - d), -30, 30)[..., None]; return wisch(a * (1 - m) + b * m, 420 * v, w)


def fokus(A, B, p, x):
    """Schaerfe wandert: altes Bild zerfliesst in Lichtscheiben, neues zieht scharf."""
    a, b = linse(schieb(A, s=1 + .06 * ss(p)), 30 * ss(p / .62)), linse(schieb(B, s=1.07 - .07 * (1 - (1 - kl(p)) ** 2)), 30 * (1 - ss((p - .38) / .62))); m = ss((p - .34) / .32); return np.sqrt(np.clip(a * a * (1 - m) + b * b * m, 0, None))


def tiefe(A, B, p, x):
    """Kamera faehrt in die Tiefe: Nahes zieht vorbei, zuerst oeffnet sich die Ferne."""
    e = ss(p); q = 1 + .55 * e * e; c = x.get('c', (W / 2, H / 2)); z = x['zA']; Z = cv2.warpAffine(z, np.float32([[q, 0, c[0] / 4 * (1 - q)], [0, q, c[1] / 4 * (1 - q)]]), (480, 270), borderMode=1); n = dunstfeld(x['t'], 4, 2.)
    m = gross(SM(e * 1.75 - Z * .95 - n * .28, 0, .42))[..., None]; a = cv2.warpAffine(A, np.float32([[q, 0, c[0] * (1 - q)], [0, q, c[1] * (1 - q)]]), (W, H), flags=1, borderMode=1); return linse(a, 13 * e) * (1 - m) + linse(schieb(B, s=1.12 - .12 * (1 - (1 - kl(p)) ** 2.5)), 9 * (1 - ss(p * 1.35))) * m


# ================================================================== Film, Panzer, Farbe
def filmriss(A, B, p, x):
    """Der Film springt im Bildfenster: Bildstrich laeuft durch, Licht flackert, dann laeuft die alte Rolle."""
    r = np.random.default_rng(x['seed'] + int(p * x['dauer'] * 25)); o = -(s5(p) * 2.0) * H; o += 26 * math.sin(40 * p) * (1 - p); k = int(math.floor(-o / (H + 46))); d = -o - k * (H + 46); im = np.zeros((H, W, 3), 'f4')
    for j, y in ((k, -d), (k + 1, H + 46 - d)):
        q = A if j < 1 else B; a, b = max(0, int(y)), min(H, int(y) + H)
        if b > a: im[a:b] = q[a - int(y):b - int(y)]
    v = math.sin(math.pi * kl(p)); im = wisch(im, 90 * v, math.pi / 2) * (1 + (r.random() - .35) * 1.1 * v); s = r.integers(0, W, 5)
    for u in s: im[:, u:u + int(r.integers(1, 3))] += .30 * v
    return im + v * .10


def schlitz(A, B, p, x):
    """Sehschlitz des Panzers: Klappe faellt, dahinter die andere Sicht."""
    e = 1 - math.sin(math.pi * kl(p)) ** .8 if x.get('zu', 1) else 1; h = mix(.035, .62, e); im = A if p < .5 else B; y = np.abs(YY - H * .5) / H; xx = np.abs(XX - W * .5) / W
    kx = np.maximum(xx - .44, 0) * 3 * (1 - e); d = h * .82 - y - kx; m = SM(d, -.002, .010); d_, f_, ro = erde(); st = .055 + .05 * fbm(12, W // 2, H // 2, 20, 4).repeat(2, 0).repeat(2, 1); kante = np.exp(-np.abs(d) / .012) * .22 * SM(YY / H, .3, .75)
    c = (st + kante)[..., None] * np.array((1.05, 1., .95), 'f4'); return im * m[..., None] + c * (1 - m[..., None])


@functools.lru_cache(8)
def striche(seed, n=5):
    """Breite Pinselstriche (halbe Groesse): Zeitpunkt, zu dem eine Stelle bemalt wird, und Borstenrelief"""
    g = np.random.default_rng(seed); T = np.full((540, 960), 9., 'f4'); R = np.zeros((540, 960), 'f4'); v = fbm(seed + 9, 960, 540, 5, 5) - .5
    for k in range(n):
        y0 = 540 * (k + .5) / n + g.uniform(-16, 16); hgt = 540 / n * .86; X = HX if k % 2 == 0 else 960 - HX; y = HY - y0 - (HX - 480) * g.uniform(-.08, .08) - 13 * np.sin(HX / 210 + k) + 10 * v; q = np.random.default_rng(seed + k)
        b = sum(cv2.resize(cv2.GaussianBlur(q.normal(0, 1, (1, 540)).astype('f4'), (0, 0), w), (540, 1)) * h * w ** .5 for w, h in ((14, .55), (5, .35), (1.6, .22))); b = (b - b.min()) / (b.max() - b.min())
        borst = cv2.remap(b, np.clip(y + hgt, 0, 2 * hgt) / (2 * hgt) * 539, np.zeros_like(y), 1); innen = np.abs(y) < hgt * (.84 + .16 * borst + .10 * v)
        t = k * .125 + (X / 960) * .24 + (1 - borst) * .045 + .02 * v; N = innen & (t < T); T[N] = t[N]; R[N] = borst[N]
    return T, R


def pinsel(A, B, p, x):
    """Farbe wird mit breiten Strichen aufgetragen (abwechselnd Dunkelgelb und Grau); aus der nassen Farbe tritt die naechste Aufnahme hervor."""
    T, R = striche(x['seed']); d = p * 1.30 - T; r = gross(cv2.GaussianBlur(R, (0, 0), 1.2)); D = gross(d); m = SM(D, 0, .006)[..., None]; nass = (1 - SM(D, .05, .30))[..., None]
    gy = cv2.GaussianBlur(cv2.Sobel(r, 5, 0, 1, ksize=5) / 20, (0, 0), 1.); wulst = np.exp(-((D - .006) / .006) ** 2); li = .70 + .42 * r + np.clip(-gy * 1.0, -.22, .20) + .22 * wulst; F_ = x.get('farben', ((.17, .33, .42), (.205, .20, .19), (.17, .33, .42), (.205, .20, .19), (.17, .33, .42)))
    k = np.clip((YY / H * 5).astype('i4'), 0, 4); f = np.array(F_, 'f4')[k]; f = gross(cv2.GaussianBlur(cv2.resize(f, (480, 270), interpolation=3), (0, 0), 1.5)); n = gross(fbm(3, 960, 540, 6, 5)); f = f * (.88 + .24 * n)[..., None]
    c = f * li[..., None] + (np.clip(-gy * 1.4 - .12, 0, .3) * .16 + .06 * wulst)[..., None]; sch = gross(cv2.GaussianBlur(cv2.resize(m[..., 0], (480, 270)), (0, 0), 3))[..., None]
    b = B * (1 - nass) + c * nass; return A * (1 - .45 * sch * (1 - m)) * (1 - m) + b * m


@functools.lru_cache(1)
def stuka():
    """Umriss eines Knickfluegel-Flugzeugs von unten (halbe Groesse, weich)"""
    m = np.zeros((900, 900), 'f4'); P = lambda *q: cv2.fillPoly(m, [np.int32(np.array(q) * 16)], 1., cv2.LINE_AA, 4); P((450, 60), (474, 110), (480, 330), (470, 560), (462, 760), (438, 760), (430, 560), (420, 330), (426, 110))
    P((425, 270), (300, 292), (60, 262), (30, 300), (50, 350), (300, 402), (425, 408)); P((475, 270), (600, 292), (840, 262), (870, 300), (850, 350), (600, 402), (475, 408)); P((440, 690), (330, 706), (322, 744), (440, 762), (460, 762), (578, 744), (570, 706), (460, 690)); return m


def schatten(A, B, p, x):
    """Der Schatten eines Flugzeugs streicht ueber die Kamera und nimmt das alte Bild mit."""
    q = -0.35 + 1.75 * p; cx, cy = W * (q if x['seed'] % 2 == 0 else 1 - q), H * (.62 - .28 * p); s = 2.3; a = math.radians(62 if x['seed'] % 2 == 0 else -62); c, d = s * math.cos(a), s * math.sin(a)
    m = gross(cv2.GaussianBlur(cv2.warpAffine(stuka(), np.float32([[c / 4, -d / 4, cx / 4 - c / 4 * 450 + d / 4 * 410], [d / 4, c / 4, cy / 4 - d / 4 * 450 - c / 4 * 410]]), (480, 270)), (0, 0), 5.)); u = (XX - cx) if x['seed'] % 2 == 0 else (cx - XX); k = SM(-u + (YY - cy) * .3, -60, 420)[..., None]
    im = A * (1 - k) + B * k; dk = np.clip(m * .86 + .30 * np.exp(-(u / 700) ** 2) * math.sin(math.pi * kl(p)), 0, .93)[..., None]; return im * (1 - dk * .94)


@functools.lru_cache(16)
def _huebe(a, b):
    """kleinste Zusatzvergroesserung, bei der beide Bilder den Rahmen immer ganz fuellen"""
    for c in np.linspace(0, 4, 81):
        ok = True
        for p in np.linspace(0, 1, 26):
            e = s5(p); g = a[2] * (b[2] / a[2]) ** e * (1 + c * math.sin(math.pi * kl((p - .1) / .8)) ** 2); mx, my = mix(a[0], b[0], e), mix(a[1], b[1], e)
            for (cx, cy, q), sichtbar in ((a, p < .70), (b, p > .30)):
                if sichtbar and g / q * 1.004 < max(mx / cx, (W - mx) / (W - cx), my / cy, (H - my) / (H - cy)): ok = False
        if ok: return float(c)
    return 0.


def gleich(A, B, p, x):
    """Formgleicher Schnitt: Zeichen in A und B liegen uebereinander, dazwischen ein kurzes Verschmelzen."""
    a, b = tuple(x['a']), tuple(x['b']); e = s5(p); g = a[2] * (b[2] / a[2]) ** e * (1 + _huebe(a, b) * math.sin(math.pi * kl((p - .1) / .8)) ** 2); mx, my = mix(a[0], b[0], e), mix(a[1], b[1], e)
    def l(im, cx, cy, q): s = g / q; return cv2.warpAffine(im, np.float32([[s, 0, mx - s * cx], [0, s, my - s * cy]]), (W, H), flags=1, borderMode=cv2.BORDER_REFLECT_101)
    k = ss((p - .30) / .40); o = 0
    if k < 1: o = o + l(A, *a) * (1 - k)
    if k > 0: o = o + l(B, *b) * k
    return o


def vorbei(A, B, p, x):
    """Etwas Dunkles zieht dicht an der Kamera vorbei: davor das alte, dahinter schon das neue Bild."""
    r = 1 if x['seed'] % 2 == 0 else -1; q = -.95 + 1.9 * p; u = (XX / W - .5) * r; n = cv2.remap(wolke(17), (QX * 1.6 - p * 900 * r) % 1024, QY * 1.6, 1, borderMode=cv2.BORDER_WRAP); n = gross(n); k = u - q + .10 * (YY / H - .5); d = np.abs(k) - .30 + .05 * n; m = SM(-d, -.06, .07)[..., None]
    im = np.where((k < 0)[..., None], B, A); c = (.020 + .075 * n * SM(YY / H, 0, .6))[..., None] * np.array((1.05, 1., .95), 'f4'); return im * (1 - m) + wisch(c, 80) * m


def ueberblendung(A, B, p, x): k = ss(p); return np.sqrt(np.clip(A * A * (1 - k) + B * B * k, 0, None))


@functools.lru_cache(4)
def kratzer(seed, n=30):
    """Schaberstriche (halbe Groesse): Zeitpunkt des Abkratzens, Riefen, fliegende Farbsplitter"""
    g = np.random.default_rng(seed); T = (.80 + .16 * fbm(seed + 3, 960, 540, 9, 5)).astype('f4'); R = np.zeros((540, 960), 'f4'); v = fbm(seed + 4, 960, 540, 26, 4, 1.5) - .5; S = []
    for k in range(n):
        a = math.radians(-31 + g.normal(0, 7)); c, d = math.cos(a), math.sin(a); f = k / n; cx, cy = 480 + (g.uniform(-1, 1)) * 330, 540 * ((k * .618) % 1.); L = g.uniform(330, 620); w = g.uniform(24, 46); u = (HX - cx) * c + (HY - cy) * d; q = -(HX - cx) * d + (HY - cy) * c + 5 * np.sin(u / 90 + k)
        pr = cv2.GaussianBlur(np.random.default_rng(seed + 50 + k).normal(0, 1, (1, 400)).astype('f4'), (0, 0), 1.3); pr = (pr - pr.min()) / (pr.max() - pr.min()); ri = cv2.remap(pr, np.clip(q / w * 190 + 200, 0, 399), np.zeros_like(q), 1)
        inn = (np.abs(q) < w * (.80 + .7 * v + .16 * ri)) & (np.abs(u) < L * (1 + .5 * v)); r = 1 if k % 2 == 0 else -1; t = f * .74 + (u * r / L + 1) * .5 * .060; N = inn & (t < T); T[N] = t[N]; R[N] = ri[N]
        for _ in range(7): e = g.uniform(-1, 1); S.append((f * .74 + (e + 1) * .03, cx + e * L * r * c, cy + e * L * r * d, g.normal(220, 90) * r * c, g.normal(-160, 90), g.uniform(1.5, 5.5), g.uniform(0, 6.28), g.uniform(-14, 14)))
    return T, R, S


def kratzen(A, B, p, x):
    """Farbe wird mit dem Schaber abgekratzt: blanker Stahl blitzt auf, darunter liegt die naechste Aufnahme."""
    T, R, S = kratzer(x['seed']); d = p * 1.02 - T; D = gross(d); m = SM(D, 0, .004)[..., None]; r = gross(R); fr = (1 - SM(D, .02, .13)); rand = np.exp(-(D / .0035) ** 2) * (D > -.01); m4 = cv2.resize(m[..., 0], (480, 270), interpolation=3); sch = gross(cv2.GaussianBlur(m4, (0, 0), 2.2))[..., None]
    st = (.20 + .50 * r + .28 * np.clip(r - .72, 0, 1) * 3)[..., None] * np.array((1.03, 1., .97), 'f4'); b = B * (1 - .30 * (1 - sch)); b = b * (1 - fr[..., None] * .82) + st * fr[..., None] * .82
    o = A * (1 - .42 * sch * (1 - m)) * (1 - m) + b * m + rand[..., None] * .42 * m
    s_ = p * x['dauer']; q = o.copy()
    for t, cx, cy, vx, vy, g, w0, dw in S:
        u = s_ - t * x['dauer'] / 1.02
        if u <= 0 or u > .55: continue
        X, Y = (cx + vx * u) * 2, (cy + vy * u + 520 * u * u) * 2; w = w0 + dw * u; P = [(X + g * 2 * k * math.cos(w + a), Y + g * 2 * k * math.sin(w + a) * abs(math.cos(w))) for a, k in ((0, 1.), (1.9, .7), (3.4, 1.1), (4.8, .6))]; h = .55 + .35 * abs(math.sin(w)); cv2.fillPoly(q, [np.int32(np.array(P) * 16)], (h * .95, h, h), cv2.LINE_AA, 4)
    return q


ALLE = dict(schlamm=schlamm, kreuz=kreuz, null=null, rauch=rauch, staub=staub, blitz=blitz, flamme=flamme, reiss=reiss, fokus=fokus, tiefe=tiefe, filmriss=filmriss, schlitz=schlitz, pinsel=pinsel, schatten=schatten, gleich=gleich, vorbei=vorbei, kratzen=kratzen, blende=ueberblendung)
