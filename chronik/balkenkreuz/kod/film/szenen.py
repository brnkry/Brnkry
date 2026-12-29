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


# ================================================================== 2  Der Befehl
szene('s14', 'befehl', (.54, .62, 1.06), (.45, .40, 1.36), par=.20, du=dict(st=.22, farbe=(.80, .82, .82), seed=31), fu=dict(seed=31, n=50, st=.22))
schnitt('flamme', .90, seed=4)

szene('s15', 'befehl', (.27, .60, 1.72), (.50, .50, 1.06), par=.16, kv=.65, tx=(-20, 20), du=dict(st=.26, farbe=(.82, .82, .80), seed=32), fu=dict(seed=32, n=50, st=.24))      # erst ein Panzer, dann das ganze Feld
schnitt('tiefe', .95, c=(1010, 470))
text(53.15, 56.9, lambda im, z, t: zeile(im, t, 53.15, 56.9, 'JULI 1939'))

szene('s16', 'befehl', (.42, .50, 1.05), (.56, .30, 1.62), par=.18, kv=.8, fu=dict(seed=33, n=50, st=.24), du=dict(st=.12, farbe=(.74, .78, .76), seed=33))
schnitt('vorbei', .62, seed=3)

szene('s17', 'befehl', (.44, .48, 1.05), (.50, .50, 1.16), par=.20, zk=1.2, ab=-.10, du=dict(st=.42, farbe=(.70, .78, .84), seed=34, tempo=1.8), fu=dict(seed=34, n=90, st=.40))
schnitt('staub', .80, seed=6, farbe=(.50, .57, .62))

szene('s18', 'befehl', (.34, .60, 1.05), (.60, .58, 1.20), par=.16, zk=1., du=dict(st=.30, farbe=(.80, .82, .84), seed=35), fu=dict(seed=35, n=60, st=.30))
schnitt('rauch', .90, seed=5)

szene('s19', 'befehl', (.50, .50, 1.06), (.50, .44, 1.40), par=.14, fu=dict(seed=36, n=40, st=.20))
schnitt('tiefe', .80)

szene('s20', 'befehl', (.46, .50, 1.05), (.54, .48, 1.22), par=.20, zk=1.6, fu=dict(seed=37, n=70, st=.34), du=dict(st=.24, farbe=(.70, .75, .78), seed=37))
schnitt('reiss', .50, a=-.22, richtung=1)

szene('s21', 'befehl', (.50, .54, 1.05), (.50, .46, 1.26), par=.20, ab=-.30, tempo=.92, zk=1.4, fu=dict(seed=38, n=70, st=.32), du=dict(st=.20, farbe=(.76, .80, .80), seed=38))
schnitt('blitz', .60, a=-.06, st=18)

szene('s22', 'luft', (.50, .50, 1.05), (.52, .48, 1.28), par=.14, zk=1.4, fu=dict(seed=39, n=40, st=.20))
schnitt('schatten', 1.0, a=-.16, seed=2)

szene('s23', 'luft', (.50, .50, 1.05), (.50, .50, 1.35), par=.14, fu=dict(seed=40, n=50, st=.26))
schnitt('fokus', .70)

szene('s24', 'luft', (.50, .50, 1.05), (.50, .50, 1.25), par=.10, zk=1.4, du=dict(st=.30, farbe=(.92, .92, .91), seed=41, tempo=2.2))
schnitt('staub', 1.0, seed=3, farbe=(.94, .94, .93), st=2)


def _rand110(o, z, t, q, ort):                                            # ein Lichtsaum laeuft um den weissen Rand
    X, Y, k = ort(.772, .412); a = puls(t, 89.45, 89.9, 90.6, 91.1)
    if a > 0: o = lichtfleck(o, X, Y, 260 * k, .16 * a)
    return o * (1 - .30 * ramp(t, 88.3, 89.2) * SM(np.hypot(XX - X, YY - Y), 330 * k, 1100 * k))[..., None]
bildszene(lambda: __import__('foto').Foto('bf110', (.44, .40, .86), (.735, .412, .34), tx=(70, -90), dol=(-.04, .10), fo=.55, li=.22), 'luft', 87.96, 92.64, kv=.9, zk=1.2, du=dict(st=.55, farbe=(.93, .92, .91), seed=42, tempo=3.), nach=_rand110)
schnitt('rauch', 1.05, a=-.20, seed=6)


# ================================================================== 3  1918
szene('s26', 'ww1', (.46, .50, 1.05), (.56, .48, 1.30), par=.18, fu=dict(seed=51, n=70, st=.34), du=dict(st=.16, farbe=(.78, .78, .78), seed=51))
schnitt('kreuz', 1.15, a=-.35, c=lambda A, B, t: (960, 540), g=lambda A, B, t: 90)

szene('s27', 'ww1', (.50, .50, 1.05), (.50, .48, 1.32), par=.18, fu=dict(seed=52, n=60, st=.30))
schnitt('tiefe', .85)

szene('s28', 'ww1', (.50, .50, 1.05), (.50, .46, 1.22), par=.16, ab=.10, fu=dict(seed=53, n=60, st=.30))
schnitt('filmriss', .80, a=-.18, seed=3)
text(99.0, 101.9, lambda im, z, t: zeile(im, t, 99.0, 101.9, 'MÄRZ 1918'))

F_ = lambda *a, **k: (lambda: __import__('foto').Foto(*a, **k))
bildszene(F_('F1', (.60, .52, .92), (.500, .585, .47), tx=(90, -70), dol=(-.04, .22), fo=.5), 'ww1farbe', 101.20, 105.56, kv=.8, fu=dict(seed=54, n=60, st=.30))
schnitt('fokus', .75)

bildszene(F_('F2', (.52, .56, .92), (.44, .60, .52), tx=(80, -60), dol=(-.04, .22), fo=.5), 'ww1farbe', 105.56, 109.28, kv=.7, fu=dict(seed=55, n=80, st=.40), du=dict(st=.20, farbe=(.62, .66, .66), seed=55), hell=1.18)
schnitt('schatten', 1.0, a=-.16, seed=3)

def _w(t, p): return .30 * ss((t - 109.28) / 4.2) + .70 * s5((t - 112.6) / 3.2)
bildszene(F_('F5', (.50, .52, .98), (.555, .335, .50), tx=(90, -60), dol=(-.05, .24), fo=.5), 'ww1farbe', 109.28, 116.90, weg_=_w, fu=dict(seed=56, n=60, st=.30))
schnitt('vorbei', .66, seed=4)
text(110.7, 114.4, lambda im, z, t: zeile(im, t, 110.7, 114.4, 'KAMPFWAGEN A7V', 'RUND 20 GEBAUT'))

def _wotan(o, z, t, q, ort):
    for s_, a, y in (('WOTAN', 117.52, 800), ('MEPHISTO', 118.54, 884)): o = lege(o, wort(s_, 66), 120 + 22 * (1 - s5((t - a) / .7)), y, ramp(t, a, a + .35) * (1 - ramp(t, 120.0, 120.35)), schatten=.6)
    return o
bildszene(F_('F4', (.52, .52, .74), (.665, .415, .47), tx=(70, -60), dol=(-.04, .20), fo=.55), 'ww1farbe', 116.90, 119.64, kv=.8, fu=dict(seed=57, n=60, st=.28), nach=_wotan)
schnitt('fokus', .62)

szene('s29', 'ww1', (.50, .50, 1.05), (.50, .50, 1.22), par=.16, zk=1.8, fu=dict(seed=58, n=60, st=.30))
schnitt('reiss', .52, a=-.22, richtung=-1)

bildszene(F_('F3', (.52, .50, .95), (.34, .50, .50), tx=(90, -80), dol=(-.04, .24), fo=.5), 'ww1farbe', 122.20, 125.58, kv=.7, fu=dict(seed=59, n=60, st=.30))
schnitt('rauch', .95, seed=7)

def _balken(o, z, t, q, ort):
    X, Y, k = ort(.300, .392); a = 1 - ramp(t, 131.55, 131.85); r = 47 * k
    b = ramp(t, 126.30, 126.75) * a; M = wort('BALKENKREUZ', 118); o = lege(o, M, 1010 + 26 * (1 - s5((t - 126.3) / .9)), 520, b * (1 - ramp(t, 129.5, 129.9)), schatten=.55)
    if t > 130.45:                                                         # die geraden Balken
        g = np.zeros((H, W), 'f4'); p, q_ = s5((t - 130.48) / .55), s5((t - 130.78) / .55)
        for d in (-1, 1): linie(g, X + d * r * .30, Y - r * 2.6, X + d * r * .30, Y - r * 2.6 + 5.2 * r, p, 3); linie(g, X - r * 2.6, Y + d * r * .30, X - r * 2.6 + 5.2 * r, Y + d * r * .30, q_, 3)
        o = auftrag(o, g, a, (1., 1., 1.), .5, .25)
    return o
bildszene(F_('pz4', (.42, .40, .86), (.335, .385, .40), tx=(70, -80), dol=(-.04, .16), fo=.5), 'befehl', 125.58, 131.86, kv=.8, fu=dict(seed=60, n=60, st=.30), du=dict(st=.16, farbe=(.86, .88, .90), seed=60), nach=_balken)
schnitt('fokus', .80)

szene('s30', 'befehl', (.44, .46, 1.06), (.36, .42, 1.45), par=.16, zk=.5, fu=dict(seed=61, n=50, st=.24), du=dict(st=.22, farbe=(.84, .86, .86), seed=61))
schnitt('tiefe', .90, c=(980, 420))


# ================================================================== 4  Oktober 1939
szene('s31', 'polen', (.50, .52, 1.05), (.48, .46, 1.26), par=.22, zk=.9, du=dict(st=.30, farbe=(.30, .33, .36), seed=71, tempo=2.), fu=dict(seed=71, n=110, st=.60, farbe=(.45, .72, 1.), zug=(16, -26)))
schnitt('flamme', .85, seed=7)

szene('s32', 'befehl', (.46, .52, 1.05), (.58, .44, 1.34), par=.14, tx=(-20, 20), fu=dict(seed=72, n=50, st=.22), du=dict(st=.24, farbe=(.80, .82, .82), seed=72))
schnitt('rauch', .95, seed=8)
text(140.45, 144.0, lambda im, z, t: zeile(im, t, 140.45, 144.0, 'OKTOBER 1939'))

def _verboten(o, z, t, u, ort):                                           # wo das Kreuz vorn sass: es wird weggewischt
    a = ramp(t, 144.95, 145.35)
    if a <= 0 or t > 147.4 or 's33_turm' not in SPUR: return o
    x, y, s, w = spur('s33_turm', u); X, Y, m = ort(x, y); l = 88 * s * m; P = kreuzecken(l, l * .30) * (1, .92) + (X, Y); g = np.zeros((H, W), 'f4'); cv2.fillPoly(g, [np.int32(P * 16)], 1., cv2.LINE_AA, 4); g = cv2.GaussianBlur(g, (0, 0), 1.1)
    n = gross(fbm(74, 960, 540, 22, 5, 1.6)); q = (t - 146.10) / .75; weg_ = SM((XX - X + l) / (2 * l) + .55 * (n - .5), q * 1.5 - .42, q * 1.5 - .20) if q > 0 else 1.; k = (g * weg_ * a)[..., None] * .92; hell_ = .50 + .55 * o.mean(2, keepdims=True); return o * (1 - k) + k * hell_ * np.array((.95, .98, 1.), 'f4')
szene('s33', 'befehl', folge('s33_turm', 144.4, 146.6, 1.05, 1.42, (.5, .5), (0, .06)) if 's33_turm' in SPUR else (.50, .50, 1.05), None if 's33_turm' in SPUR else (.50, .42, 1.3), par=.16, zk=1.2, nach=_verboten, fu=dict(seed=73, n=60, st=.30))
schnitt('vorbei', .60, seed=6)

def _licht(liste, st_=.34):                                               # Zeichen leuchten kurz auf, wenn sie genannt werden
    def f(o, z, t, u, ort):
        for n, a, e, r in liste:
            k = puls(t, a, a + .22, e, e + .5)
            if k <= 0 or n not in SPUR: continue
            q = SPUR[n]
            if not q['von'] - 2 <= u <= q['von'] + len(q['p']) + 1: continue
            x, y, s, w = spur(n, u); X, Y, m = ort(x, y); R = r * s * m; d = np.exp(-(((QX * 4 - X) ** 2 + (QY * 4 - Y) ** 2) / (R * R)) ** 1.4).astype('f4'); d = gross(d); w_ = SM(o.max(2), .45, .8) * d; o = o * (1 - .26 * k * (1 - d))[..., None] + (w_ * k * st_)[..., None] + gross(cv2.GaussianBlur(klein(w_, 4), (0, 0), 6))[..., None] * k * .8
        return o
    return f
szene('s36', 'krieg', (.60, .56, 1.05), (.52, .42, 1.30), par=.14, zk=.9, tempo=1.25, nach=_licht([('s36_seite', 149.70, 150.15, 80), ('s36_heck', 150.55, 151.4, 80)]), fu=dict(seed=75, n=50, st=.24))
schnitt('reiss', .52, a=-.22, richtung=1)

szene('s35', 'krieg', folge('s35_kreuz', 152.2, 154.4, 1.05, 2.05) if 's35_kreuz' in SPUR else (.45, .50, 1.05), None if 's35_kreuz' in SPUR else (.5, .5, 1.5), par=.12, zk=.8, nach=_licht([('s35_kreuz', 154.15, 155.1, 100)], .5), fu=dict(seed=76, n=50, st=.22))
schnitt('tiefe', .75)

szene('s69', 'krieg', (.50, .50, 1.05), (.50, .44, 1.45), par=.16, zk=.8, fu=dict(seed=77, n=50, st=.24))
schnitt('fokus', .62)

szene('s79', 'krieg', folge('s79_kreuz', 158.0, 160.0, 1.05, 1.75) if 's79_kreuz' in SPUR else (.50, .50, 1.05), None if 's79_kreuz' in SPUR else (.5, .5, 1.5), par=.12, zk=.8, fu=dict(seed=78, n=50, st=.24))
schnitt('blende', .40, a=-.05)


# ================================================================== 5  Aus der Luft
szene('s37', 'luft', (.42, .50, 1.05), (.55, .52, 1.32), par=.06, zk=1.6, dr=(-.02, .03), du=dict(st=.40, farbe=(.90, .91, .92), seed=81, tempo=3.))
schnitt('rauch', 1.15, a=-.18, seed=9)

szene('s38', 'luft', (.46, .52, 1.05), (.50, .50, 1.30), par=.18, fu=dict(seed=82, n=60, st=.30))
schnitt('fokus', .62)

szene('s39', 'krieg', (.46, .52, 1.05), (.56, .54, 1.34), par=.18, zk=.9, du=dict(st=.30, farbe=(.42, .46, .48), seed=83, tempo=1.8), fu=dict(seed=83, n=90, st=.45, farbe=(.55, .78, 1.), zug=(14, -20)))
schnitt('staub', .80, seed=8)

szene('s40', 'luft', (.54, .52, 1.05), (.58, .40, 1.40), par=.20, fu=dict(seed=84, n=60, st=.30), du=dict(st=.18, farbe=(.84, .86, .86), seed=84))
schnitt('tiefe', .85, c=(1100, 420))
text(177.25, 180.45, lambda im, z, t: zeile(im, t, 177.25, 180.45, '14. MAI 1940', 'FRANKREICH'))

szene('s41', 'luft', (.52, .50, 1.05), (.48, .50, 1.24), par=.22, zk=1., fu=dict(seed=85, n=60, st=.30))
schnitt('vorbei', .60, seed=5)

szene('s42', 'luft', (.50, .46, 1.05), (.52, .42, 1.30), par=.10, zk=1.6, du=dict(st=.35, farbe=(.93, .93, .92), seed=86, tempo=4.))
schnitt('schatten', .95, a=-.20, seed=4)

szene('s43', 'luft', (.42, .50, 1.05), (.36, .38, 1.55), par=.20, zk=3.)
schnitt('tiefe', .62, c=(700, 380))

szene('s44', 'luft', (.50, .50, 1.10), (.42, .52, 1.75), par=.04, zk=3., dr=(.02, -.03))
schnitt('null', .62, a=-.10, c=lambda A, B, t: (860, 420), g=lambda A, B, t: 190, v=1.0)

def _wackel(o, z, t, u, ort): return schieb(o, *stoss(t, 186.95, 20, .8, 45), 1.03) if 186.9 < t < 187.8 else o
szene('s45', 'krieg', (.52, .50, 1.05), (.50, .50, 1.20), par=.18, zk=1.4, nach=_wackel, fu=dict(seed=87, n=110, st=.40), du=dict(st=.28, farbe=(.62, .66, .68), seed=87, tempo=2.))
schnitt('blitz', .60, a=-.06, st=26)


# ================================================================== 6  Erbeutete Panzer
szene('s46', 'krieg', (.50, .50, 1.05), (.52, .40, 1.32), par=.18, zk=1., fu=dict(seed=91, n=60, st=.30), du=dict(st=.20, farbe=(.70, .74, .74), seed=91))
schnitt('staub', .90, seed=9)

szene('s47', 'winter', (.50, .50, 1.05), (.40, .44, 1.34), par=.20, fu=dict(seed=92, n=130, st=.55, farbe=(1., 1., 1.), zug=(-10, 16)))
schnitt('fokus', .70)

bildszene(F_('schnee', (.42, .50, .96), (.60, .42, .66), tx=(80, -70), dol=(-.05, .22), fo=.5), 'winter', 197.0, 199.94, kv=.7, fu=dict(seed=93, n=150, st=.60, farbe=(1., 1., 1.), zug=(-12, 18)))
schnitt('tiefe', .80)

szene('s48', 'winter', (.56, .50, 1.05), (.46, .44, 1.24), par=.16, fu=dict(seed=94, n=130, st=.55, farbe=(1., 1., 1.), zug=(-12, 18)), du=dict(st=.18, farbe=(.92, .92, .92), seed=94))
schnitt('vorbei', .62, seed=8)

bildszene(F_('T34', (.46, .44, .92), (.300, .285, .44), tx=(80, -80), dol=(-.05, .22), fo=.5), 'krieg', 204.18, 207.82, kv=.9, fu=dict(seed=95, n=60, st=.30))
schnitt('rauch', .95, seed=3)

szene('s49', 'krieg', (.52, .50, 1.05), (.42, .46, 1.32), par=.18, zk=.8, fu=dict(seed=96, n=60, st=.30), du=dict(st=.16, farbe=(.70, .74, .74), seed=96))
schnitt('reiss', .50, a=-.22, richtung=-1)

szene('s50', 'krieg', (.66, .42, 1.30), (.66, .36, 1.70), par=.0, zk=1.6)
schnitt('schlitz', .60, a=-.26)

szene('s51', 'krieg', folge('s51_kreuz', 212.2, 213.8, 1.05, 1.95) if 's51_kreuz' in SPUR else (.5, .5, 1.05), None if 's51_kreuz' in SPUR else (.54, .80, 1.7), par=.10, zk=.7, nach=_licht([('s51_kreuz', 213.55, 214.2, 110)], .3), fu=dict(seed=98, n=50, st=.24))
schnitt('blitz', .60, a=-.06, st=20)


# ================================================================== 7  Die Amerikaner
szene('s52', 'krieg', (.44, .50, 1.05), (.58, .46, 1.24), par=.20, fu=dict(seed=101, n=60, st=.30), du=dict(st=.30, farbe=(.86, .88, .88), seed=101))
schnitt('staub', .85, seed=11)

szene('s53', 'krieg', (.50, .50, 1.05), (.60, .40, 1.5), par=.14, zk=.7, fu=dict(seed=102, n=50, st=.24))
schnitt('fokus', .70)

szene('s54', 'krieg', (.46, .46, 1.05), (.50, .40, 1.3), par=.14, zk=.8, fu=dict(seed=103, n=50, st=.24))
schnitt('gleich', .80, a=-.35, **{'a': (960, 540, 100), 'b': (960, 540, 100)}) if False else schnitt('vorbei', .62, seed=10)

szene('s55', 'krieg', (.52, .50, 1.05), (.46, .46, 1.30), par=.22, fu=dict(seed=104, n=60, st=.28), du=dict(st=.14, farbe=(.80, .82, .84), seed=104))
schnitt('tiefe', .85)

szene('s56', 'krieg', (.50, .50, 1.05), (.56, .46, 1.24), par=.20, fu=dict(seed=105, n=70, st=.32), du=dict(st=.24, farbe=(.84, .86, .88), seed=105))
schnitt('schlamm', .98, c=(980, 520), seed=33)
