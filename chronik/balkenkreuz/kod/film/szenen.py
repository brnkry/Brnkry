"""Alle Szenen des Films in Reihenfolge.  Zeiten = Sekunden im Film (Erzaehlung)."""
from buehne import *


# ================================================================== 1  Polen 1939
def _k(t, u, p):
    x, y, s, w = spur('s01_kreuz', u); q = s5(t / 4.6); return mix(.62, x / W, .20 + .80 * q), mix(.50, y / H + .02, q), 1.05 + .62 * q
szene('s01', 'polen', _k, par=.12, fo=.45, ab=2 / 25, zk=.8, du=dict(st=.30, farbe=(.74, .76, .76), seed=3), fu=dict(seed=3, n=70, st=.32))
text(.15, 3.70, lambda im, z, t: zeile(im, t, .15, 3.70, 'POLEN', 'SEPTEMBER 1939'))

szene('s02', 'polen', (.50, .50, 1.05), (.55, .54, 1.22), par=.22, zk=2.2, fu=dict(seed=5, n=60, st=.35), du=dict(st=.16, farbe=(.62, .70, .74), seed=5), ton=(.97, 1., 1.03))
schnitt('schlamm', .98, c=(1010, 560), seed=11)

ZUEGE = ((-430, -170, 400, 30, 150, 0., .20), (420, -60, -400, 150, 140, .25, .20), (-60, -400, 40, 400, 150, .50, .20), (-420, 60, 440, -70, 130, .74, .18))
def _schmier(im, z, t, u): x, y, s, w = spur('s03_kreuz', u); return schmier_auf(im, 21, ZUEGE, x, y, .43 * s, w, t - 8.36, .74)
def _k(t, u, p): x, y, s, w = spur('s03_kreuz', u); q = s5((t - 6.7) / 1.9); return mix(.5, x / W, q), mix(.5, y / H, q), 1.05 + .10 * p + .98 * q
szene('s03', 'polen', _k, par=.10, fo=.6, zk=.7, vor=_schmier, fu=dict(seed=7, n=60, st=.30), du=dict(st=.18, farbe=(.66, .72, .76), seed=7))
schnitt('staub', .80, seed=2)

szene('s04', 'polen', (.46, .50, 1.05), (.54, .52, 1.24), par=.20, tx=(24, -24), du=dict(st=.30, farbe=(.72, .74, .74), seed=8), fu=dict(seed=8, n=60, st=.30))
schnitt('tiefe', .85)


def _sturz(t, u, p):                                                      # auf "zielen" stuerzt die Kamera auf das Kreuz, dann oeffnet sie sich auf die ganze Kolonne
    x, y, s, w = spur('s05_k1', u); a, b = (t - 13.60) / .34, ss((t - 14.92) / 1.75); q = (1 - (1 - kl(a)) ** 3) * (1 - b); fe = .05 * math.exp(-max(0, t - 13.94) * 9) * math.sin(max(0, t - 13.94) * 26) if t > 13.94 else 0
    s = (1.06 + .05 * ss((t - 11.48) / 2)) ** (1 - q) * (2.75 * (1 + .05 * (t - 13.9))) ** q * (1 + fe); s = s if b < 1 else 1.06 + .012 * (t - 16.67); return mix(.5, x / W, q), mix(.5, y / H, q), max(1.045, s)
def _leucht(o, z, t, u, ort):
    k = ramp(t, 16.2, 17.2) * (1 - .5 * ramp(t, 18.5, 19.2)); a = 0
    if k <= 0: return o
    for n, r in (('s05_k1', 62), ('s05_k2', 46), ('s05_k3', 40)):
        q = SPUR[n]
        if not q['von'] <= u <= q['von'] + len(q['p']): continue
        x, y, s, w = spur(n, u); X, Y, m = ort(x, y); rr = r * s * m; a = a + np.exp(-(((QX * 4 - X) ** 2 + (QY * 4 - Y) ** 2) / (rr * rr)) ** 1.5) * min(1, (u - q['von']) / 14)
    a = gross(np.clip(a, 0, 1).astype('f4') if not np.isscalar(a) else np.zeros((270, 480), 'f4')); h = o.max(2); w = SM(h, .62, .90) * a; o = o * (1 - .34 * k * (1 - a))[..., None]
    return o + (w * k * .30)[..., None] + gross(cv2.GaussianBlur(klein(w, 4), (0, 0), 6))[..., None] * k * .95 * np.array((.95, .97, 1.), 'f4')
szene('s05', 'polen', _sturz, par=.08, fo=.5, zk=.8, ton=(.915, .99, 1.055), nach=_leucht, fu=dict(seed=12, n=50, st=.24), du=dict(st=.14, farbe=(.60, .70, .76), seed=12), look=dict(weich=.10))
schnitt('rauch', 1.05, a=-.16, seed=4)


# --- Blick durch das Zielfernrohr
@functools.lru_cache(1)
def _rohr():
    r = np.hypot(XX - W / 2, YY - H / 2); R = 575.; innen = 1 - SM(r, R - 3, R + 1); g = np.arctan2(YY - H / 2, XX - W / 2); ring = np.exp(-((r - R - 9) / 7) ** 2) * (.10 + .16 * np.clip(np.cos(g + 2.2), 0, 1) ** 3) + np.exp(-((r - R - 34) / 16) ** 2) * (.030 + .05 * np.clip(np.cos(g + 2.4), 0, 1) ** 2); rand = SM(r, R * .72, R) ** 1.6
    sp = np.exp(-(((XX - W * .36) / 210) ** 2 + ((YY - H * .20) / 60) ** 2)) * .05; return innen.astype('f4'), ring.astype('f4'), rand.astype('f4'), (sp * innen).astype('f4'), r.astype('f4')
@functools.lru_cache(1)
def _strichbild():
    m = np.zeros((H, W), 'f4'); c = (W / 2, H / 2)
    for a in (-1, 1): linie(m, c[0] + a * 70, c[1], c[0] + a * 552, c[1], 1, 2.6)
    linie(m, c[0], c[1] + 74, c[0], c[1] + 540, 1, 2.6)
    for k in range(1, 6):
        for a in (-1, 1): linie(m, c[0] + a * (70 + k * 72), c[1] - (17 if k % 2 == 0 else 10), c[0] + a * (70 + k * 72), c[1] + (17 if k % 2 == 0 else 10), 1, 2.4)
        linie(m, c[0] - (22 if k % 2 == 0 else 12), c[1] + 74 + k * 66, c[0] + (22 if k % 2 == 0 else 12), c[1] + 74 + k * 66, 1, 2.4)
    P = np.array([(0, 0), (17, 32), (6, 32), (0, 20), (-6, 32), (-17, 32)]) + c; cv2.fillPoly(m, [np.int32(P * 16)], 1., cv2.LINE_AA, 4); return cv2.GaussianBlur(m, (0, 0), .8)
def _fern(o, z, t, u, ort):
    innen, ring, rand, sp, r = _rohr(); x, y, s, w = spur('s07_k1', u); X, Y, m = ort(x, y); br = 34 * s * m                # br = halbe Breite des Kreuzes im Bild
    f = 1 + .055 * (r / 575) ** 2; q = cv2.remap(o, W / 2 + (XX - W / 2) * f, H / 2 + (YY - H / 2) * f, 1, borderMode=1); ro = cv2.remap(o[..., 2], W / 2 + (XX - W / 2) * f * 1.0045, H / 2 + (YY - H / 2) * f * 1.0045, 1, borderMode=1); bl = cv2.remap(o[..., 0], W / 2 + (XX - W / 2) * f * .9955, H / 2 + (YY - H / 2) * f * .9955, 1, borderMode=1)
    o = np.dstack([bl, q[..., 1], ro]) * np.array((.90, 1.0, .97), 'f4'); o = o * (1 - .72 * rand)[..., None]; g = _strichbild(); o = o * (1 - g[..., None] * .93) + (cv2.GaussianBlur(g, (0, 0), 2.) * (1 - g) * .10)[..., None]
    a = ramp(t, 21.70, 22.0) * (1 - ramp(t, 24.0, 24.35))                                                                    # Klammern schliessen sich um das Kreuz: Entfernung schaetzen
    if a > 0:
        l = np.zeros((H, W), 'f4'); d = mix(210, br, s5((t - 21.75) / .85))
        for v in (-1, 1): linie(l, X + v * d, Y - br * 1.55, X + v * d, Y + br * 1.55, 1, 3); linie(l, X + v * d, Y - br * 1.55, X + v * (d + 13), Y - br * 1.55, 1, 3); linie(l, X + v * d, Y + br * 1.55, X + v * (d + 13), Y + br * 1.55, 1, 3)
        k = ramp(t, 22.55, 22.9); linie(l, X - d, Y + br * 1.55 + 20, X - d + 2 * d * k, Y + br * 1.55 + 20, 1, 2.4) if k > 0 else None; o = auftrag(o, l, a, (.93, .97, 1.), .6, .30)
    k = puls(t, 24.30, 24.42, 24.55, 25.3); o = o * (1 + .10 * k * np.exp(-(r / 190) ** 2))[..., None] * (1 - .35 * ramp(t, 24.3, 25.2) * SM(r, 180, 575))[..., None]
    o = o * innen[..., None] + ring[..., None] * np.array((1.05, 1., .93), 'f4') + sp[..., None]; return o + .006
def _ziel(t, u, p):
    x, y, s, w = spur('s07_k1', u); a = s5((t - 19.95) / 1.15); b = s5((t - 23.75) / .72); ein = 1 - ss((t - 18.98) / 1.3); S = 1.95 + .25 * a + .55 * b + .12 * ramp(t, 24.4, 25.8); du_, dv = -52 / W / S * (1 - b), 34 / H / S * (1 - b)
    return mix(.50, x / W + du_, a) + .035 * ein, mix(.50, y / H + dv, a) - .02 * ein, S
szene('s07', 'polen', _ziel, par=.05, zk=1.3, tempo=.70, nach=_fern, sat=.86, look=dict(vig=.25))
schnitt('fokus', .75)


# --- 40 x 40 Zentimeter
def _nr(t):                                                               # erst rollt der Panzer heran, dann wird es langsam
    x = t - 25.80; I = lambda q: q ** 3 - q ** 4 / 2 if q < 1 else q - .5; a = max(0, x - 1.85) / .6; return max(0, 25 * (1.25 * x - .82 * .6 * I(a)))
def _turm(t, u, p): x, y, s, w = spur('s10_turm', u); q = s5((t - 26.0) / 2.4); return mix(.5, x / W - .015, q), mix(.5, y / H + .045, q), 1.06 + .60 * q + .035 * (t - 28) * (t > 28)
def _mass(o, z, t, u, ort):
    a = ramp(t, 27.45, 27.7) * (1 - ramp(t, 31.42, 31.6))
    if a <= 0: return o
    x, y, s, w = spur('s10_turm', u); X, Y, m = ort(x - 8 * s, y + 6 * s); l = 96 * s * m; P = kreuzecken(l, l * .30) * (1, .86) + (X, Y); p = s5((t - 27.50) / .85); fl = np.zeros((H, W), 'f4'); cv2.fillPoly(fl, [np.int32(P * 16)], 1., cv2.LINE_AA, 4)
    o = o * (1 - .30 * a * ramp(t, 27.5, 28.3) * SM(np.hypot(XX - X, (YY - Y) * 1.2), l * 1.3, l * 4.4))[..., None]; fl = cv2.GaussianBlur(fl, (0, 0), 1.)[..., None] * ramp(t, 27.95, 28.35) * a; o = o * (1 - .60 * fl) + .60 * fl * (.55 + .55 * o.mean(2, keepdims=True))
    g = np.zeros((H, W), 'f4'); polyzug(g, P, p, 3.2); h = l * .86
    p = s5((t - 28.22) / .42); xr = X + l + 46                                # Hoehe
    if p > 0: linie(g, xr, Y + h, xr, Y - h * (2 * p - 1), 1, 2.6); linie(g, X + l * .34, Y + h, xr + 13, Y + h, p, 1.6); linie(g, X + l * .34, Y - h, xr + 13, Y - h, p, 1.6)
    p = s5((t - 29.78) / .42); yu = Y + h + 50                               # Breite
    if p > 0: linie(g, X - l, yu, X - l + 2 * l * p, yu, 1, 2.6); linie(g, X - l, Y + l * .30, X - l, yu + 13, p, 1.6); linie(g, X + l, Y + l * .30, X + l, yu + 13, p, 1.6)
    o = auftrag(o, g, a, (1., 1., 1.), .5, .22); M = wort('40 cm', 60)
    b = a * ramp(t, 28.35, 28.65); o = lege(o, M, xr + 30, Y - M.shape[0] / 2, b, schatten=.7); b = a * ramp(t, 29.92, 30.2); return lege(o, M, X - M.shape[1] / 2, yu + 24, b, schatten=.7)
szene('s10', 'polen', _turm, par=.10, fo=.6, zk=.9, nr=_nr, ton=(.90, .985, 1.055), nach=_mass, du=dict(st=.20, farbe=(.60, .68, .72), seed=15), fu=dict(seed=15, n=60, st=.34), hell=.93)
schnitt('blitz', .62, a=-.06, st=20)

szene('s09', 'polen', (.44, .50, 1.05), (.55, .52, 1.30), par=.16, zk=1.2, fu=dict(seed=16, n=40, st=.22), ton=(1.0, 1., 1.02))
schnitt('schlitz', .62, a=-.26)

szene('s08', 'polen', (.48, .50, 1.05), (.56, .54, 1.24), par=.22, zk=2.4, ton=(.96, 1., 1.03), fu=dict(seed=17, n=60, st=.32), du=dict(st=.18, farbe=(.58, .66, .72), seed=17))
schnitt('staub', .70, seed=5, farbe=(.42, .50, .56))

szene('s11', 'polen', (.60, .66, 1.38), (.64, .66, 1.58), par=.14, tx=(16, -16), ton=(.98, 1., 1.02), fu=dict(seed=18, n=60, st=.30), look=dict(weich=.22))
schnitt('kratzen', .85, seed=7)

def _k(t, u, p): x, y, s, w = spur('s12_kreuz', u); q = s5((t - 39.2) / 2.9); r = ramp(t, 38.9, 40.2); return mix(.5, x / W, r), mix(.5, y / H, r), 1.05 + 1.05 * q / max(.62, s) * .80 + .05 * p
szene('s12', 'polen', _k, par=.08, fo=.6, zk=.7, fu=dict(seed=19, n=60, st=.30))
schnitt('pinsel', .95, seed=3)

def _k(t, u, p): x, y, s, w = spur('s13_kreuz', u); q = s5((t - 44.6) / 2.6); return mix(.5, x / W - .03, q), mix(.5, y / H, q), 1.08 + .42 * q
szene('s13', 'polen', _k, par=.10, fo=.6, zk=.7, ton=(.95, 1., 1.03), fu=dict(seed=20, n=60, st=.30))
schnitt('fokus', .60)
