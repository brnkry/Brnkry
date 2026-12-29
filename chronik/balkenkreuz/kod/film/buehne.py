"""Buehne: baut aus Aufnahme oder Foto eine Szene mit Kamerafahrt, Schaerfe, Rauch, Staub und verfolgten Zeichen."""
import json, math, functools, os, cv2, numpy as np
from motor import *
from plan import MAT
from uebergang import klecks, schlamm_bild, kreuzfeld, erde
SPUR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spuren.json')))
SEG, UE, TEXTE = [], {}, []


def spur(name, u):
    """verfolgte Stelle bei Bildnummer u: x, y (Pixel der Aufnahme), Massstab, Winkel"""
    q = SPUR[name]; P = q['p']; k = kl(u - q['von'], 0, len(P) - 1); i = min(int(k), len(P) - 1); j = min(i + 1, len(P) - 1); return [mix(a, b, k - i) for a, b in zip(P[i], P[j])]


fahrt = lambda p, k=.5: (1 - k) * p + k * ss(p)                              # endet nie ganz: laeuft im Uebergang weiter


def weg(a, b, q):
    """(u, v, s) von a nach b: der Ausschnitt waechst gleichmaessig, das Ziel wandert ruhig"""
    s = a[2] * (b[2] / a[2]) ** q; r = (1 / s - 1 / a[2]) / (1 / b[2] - 1 / a[2]) if abs(b[2] - a[2]) > 1e-3 else q; return mix(a[0], b[0], r), mix(a[1], b[1], r), s


def folge(n, t0, t1, s0, s1, a=(.5, .5), d=(0, 0), nachz=.02):
    """Kamera geht von der Mitte a auf die verfolgte Stelle n zu (t0..t1), Vergroesserung s0 -> s1, danach leise weiter"""
    def k(t, u, p): x, y, s, w = spur(n, u); q = s5((t - t0) / (t1 - t0)); return mix(a[0], x / W + d[0], q), mix(a[1], y / H + d[1], q), s0 * (s1 / s0) ** q + nachz * (t - t0 if t < t1 else t1 - t0 + (t - t1) * 1.5) * .5
    return k


def szene(sid, stil, a, b=None, par=.16, fo=.4, tx=(0, 0), ty=(0, 0), dr=(0, 0), kv=.5, zk=.6, du=None, fu=None, un=None, ton=None, bahn=None, tempo=None, ab=0., nr=None, vor=None, nach=None, hell=None, look=None, von=None, bis=None, sat=None):
    """a, b = (u, v, s) Anfang/Ende oder a = Funktion(t, u, p) -> (u, v, s);  nr(t) = Bildnummer;  vor/nach = Zeichnen vor/nach der Kamera"""
    M = MAT[sid]; v, e = von if von is not None else M['von'], bis if bis is not None else M['bis']; sd = sum(map(ord, sid)); tp = tempo or M['tempo']; nr = nr or ((lambda t: float(math.floor(ab * 25 + (t - M['von'] + M['vorl']) * 25 + .5))) if tp == 1 else (lambda t: ab * 25 + (t - M['von'] + M['vorl']) * 25 * tp))    # Tempo 1: nur echte Bilder

    def f(t):
        u = nr(t); K = klip(sid); im, z = K.bild(u); u = kl(u, 0, K.n - 1); p = (t - v) / (e - v); q = fahrt(p, kv)
        if vor: im = vor(im, z, t, u)
        U, V_, S = a(t, u, p) if callable(a) else weg(a, b or a, q); d = zittern(t, zk, sd)
        o, zz, ort = kamera(im, z, U + d[0] / W / S, V_ + d[1] / H / S, S, par, fo, mix(*tx, q), mix(*ty, q), mix(*dr, q) + d[2], 2); o = f32(o)
        if sat is not None: g = cv2.transform(o, np.array([[.114, .587, .299]], 'f4'))[..., None]; o = g + (o - g) * sat
        if ton: o = o * np.array(ton, 'f4')
        if hell: o = o * (hell(t) if callable(hell) else hell)
        if un: x = un(t); o = linse_tiefe(o, zz, *x) if x[1] > .02 else o
        if bahn: o = lichtbahnen(o, *bahn)
        if du: o = dunst(o, zz, t, **du)
        if fu: o = funken(o, t, z=zz, **fu)
        if nach: o = nach(o, zz, t, u, ort)
        return o, zz
    SEG.append(dict(von=v, bis=e, f=f, stil=stil, sid=sid, look=look or {})); return f


def bildszene(F_, stil, von, bis, kv=.5, zk=.35, du=None, fu=None, ton=None, bahn=None, nach=None, look=None, weg_=None, hell=None):
    """Szene aus einem Foto: F_ = Funktion ohne Argumente, die das Foto-Objekt baut (erst bei Bedarf)."""
    F_ = functools.lru_cache(1)(F_)

    def f(t):
        p = (t - von) / (bis - von); q = weg_(t, p) if weg_ else fahrt(p, kv); o, z, ort = F_().bild(q); d = zittern(t, zk, von); o = schieb(o, d[0], d[1], d[2], 1.006)
        if ton: o = o * np.array(ton, 'f4')
        if hell: o = o * (hell(t) if callable(hell) else hell)
        if bahn: o = lichtbahnen(o, *bahn)
        if du: o = dunst(o, z, t, **du)
        if fu: o = funken(o, t, z=z, **fu)
        if nach: o = nach(o, z, t, q, ort)
        return o, z
    SEG.append(dict(von=von, bis=bis, f=f, stil=stil, sid='foto', look=look or {})); return f


def schnitt(art, dauer, a=-.10, **x):
    """Uebergang in die zuletzt eingetragene Szene"""
    UE[len(SEG) - 1] = dict(x, art=art, dauer=dauer, von=SEG[-1]['von'] + a)


def text(a, e, f): TEXTE.append((a, e, f))


# ------------------------------------------------------------------ Werkzeuge fuer verfolgte Zeichen
def linie(m, x0, y0, x1, y1, p=1., d=2.2):
    """Strich in die Maske m (float), von Anfang bis zum Anteil p gezogen, feine Kante"""
    if p <= 0: return
    p = min(p, 1.); cv2.line(m, (int(x0 * 16), int(y0 * 16)), (int((x0 + (x1 - x0) * p) * 16), int((y0 + (y1 - y0) * p) * 16)), 1., max(1, int(round(d))), cv2.LINE_AA, 4)


def auftrag(im, m, al=1., farbe=(1., 1., 1.), schatten=.45, glut=.12):
    """gezeichnete Maske sauber ins Bild: leichter Schatten, Hauch von Lichthof"""
    if al <= .004: return im
    g = cv2.GaussianBlur(m, (0, 0), .7); q = klein(g, 4); im = im * (1 - gross(np.clip(cv2.GaussianBlur(q, (0, 0), 2.6) * 2.2, 0, 1))[..., None] * schatten * al) + gross(cv2.GaussianBlur(q, (0, 0), 5))[..., None] * glut * al * np.array(farbe, 'f4')
    g = (np.clip(g, 0, 1) * al)[..., None]; return im * (1 - g) + np.array(farbe, 'f4') * g


def polyzug(m, P, p=1., d=2.2, zu=True):
    """Linienzug, der sich im Verlauf p schliesst"""
    P = np.asarray(P, 'f8'); P = np.vstack([P, P[:1]]) if zu else P; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; l = L[-1] * kl(p)
    for i in range(len(P) - 1):
        if l <= L[i]: break
        linie(m, *P[i], *P[i + 1], (l - L[i]) / max(1e-6, L[i + 1] - L[i]), d)


def kreuzecken(l=1., b=.3):
    """12 Ecken eines geraden Kreuzes (Armlaenge l, halbe Balkenbreite b)"""
    return np.array([(-b, -l), (b, -l), (b, -b), (l, -b), (l, b), (b, b), (b, l), (-b, l), (-b, b), (-l, b), (-l, -b), (-b, -b)], 'f8')


def lichtfleck(im, x, y, r, st, farbe=(.92, .96, 1.)):
    """weiches Licht um einen Punkt (additiv)"""
    d = ((QX * 4 - x) ** 2 + (QY * 4 - y) ** 2) / (r * r); return im + gross(np.exp(-d * 1.4).astype('f4') * st)[..., None] * np.array(farbe, 'f4')


# ------------------------------------------------------------------ Schlamm auf einem Zeichen (verfolgt)
@functools.lru_cache(4)
def schmiere(seed, zuege):
    """Mit der Hand verschmierter Schlamm: zuege = ((x0, y0, x1, y1, r, t0, dauer), ...) in Pixeln, Mitte (960, 540) -> Farbe, Liste (Deckung, Zeitkarte)"""
    X, Y = np.meshgrid(np.arange(960, dtype='f4') * 2, np.arange(540, dtype='f4') * 2); v1, v2, v3 = fbm(seed, 960, 540, 5, 6, 1.7) - .5, fbm(seed + 1, 960, 540, 5, 6, 1.7) - .5, fbm(seed + 2, 960, 540, 30, 4, 1.5) - .5; L_ = []; hoehe = 0
    for k, (x0, y0, x1, y1, r, t0, da) in enumerate(zuege):
        g = np.random.default_rng(seed + 9 * k); x0, y0, x1, y1 = x0 + 960, y0 + 540, x1 + 960, y1 + 540; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); bo = g.uniform(-.10, .10) * L; u = ((X - x0) * dx + (Y - y0) * dy) / L; q = ((X - x0) * -dy + (Y - y0) * dx) / L + bo * np.sin(np.clip(u / L, 0, 1) * math.pi); e = u / L
        rr = r * (1.10 - .28 * np.clip(e, 0, 1)) * (1 + .5 * v1); w = np.abs(q) / rr; n = cv2.GaussianBlur(g.normal(0, 1, (1, 700)).astype('f4'), (0, 0), 5) * 5 ** .5 * .9 + cv2.GaussianBlur(g.normal(0, 1, (1, 700)).astype('f4'), (0, 0), 1.6) * 1.6 ** .5 * .55; n = (n - n.min()) / (n.max() - n.min())
        ri = cv2.remap(n, np.clip((q / rr + 1.3) / 2.6 * 699, 0, 699) + 6 * v2, np.zeros_like(q), 1); en = np.clip(np.clip(e, 0, 1) + .30 * v2, 0, None)                           # Riefen der Finger, zum Ende hin duenner
        d = 1.55 - 1.05 * w ** 3 - 1.25 * en ** 2.2 * (1.15 - ri) - .55 * (1 - ri) + .55 * v3; a = SM(d, .30, .72) * SM(e + .10 * v1, -.05, .03) * (1 - SM(e + .22 * v2 - .16 * ri, .86, 1.02)); a = np.nan_to_num(a); L_.append((a.astype('f4'), (t0 + da * np.clip(e, 0, 1)).astype('f4'))); hoehe = np.maximum(hoehe, a * (.45 + .55 * ri + .5 * v3))
    d, f, ro = erde(); hh = gross(cv2.GaussianBlur(hoehe, (0, 0), 1.6)) * 9 + d * 7; gx, gy = cv2.Sobel(hh, 5, 1, 0, ksize=3) / 8, cv2.Sobel(hh, 5, 0, 1, ksize=3) / 8; n = 1 / np.sqrt(gx * gx + gy * gy + 1); li = np.clip((gx * .50 + gy * .62 + .60) * n, 0, 1); sp = np.clip((gx * .28 + gy * .40 + .87) * n, 0, 1) ** 40 * .10
    c = cv2.GaussianBlur(f, (0, 0), 1.2) * (.40 + 1.35 * li)[..., None] * np.array((.86, .95, 1.02), 'f4') + sp[..., None]; return c.astype('f4'), L_


def schmier_auf(im, seed, zuege, x, y, s, w, tau, vh=1., weich=1.1):
    """verfolgten Schlamm auf die Aufnahme (uint8, Quellpixel) legen: s = Massstab, vh = Hoehe/Breite, tau = Zeit (s)"""
    if tau <= 0: return im
    fa, L_ = schmiere(seed, zuege); frei = 1.
    for a, T in L_: frei = frei * (1 - a * SM(tau - T, 0, .035))
    a = gross((1 - frei).astype('f4')); li = kl(float(np.mean(im[int(kl(y - 90, 0, H - 9)):int(kl(y + 90, 9, H)), int(kl(x - 130, 0, W - 9)):int(kl(x + 130, 9, W))])) / 255 * 2.2, .55, 1.1); c, n = math.cos(w), math.sin(w); A = np.float32([[s * c, -s * vh * n, x - s * c * 960 + s * vh * n * 540], [s * n, s * vh * c, y - s * n * 960 - s * vh * c * 540]]); r = int(640 * s); x0, x1, y0, y1 = max(0, int(x - r)), min(W, int(x + r)), max(0, int(y - r)), min(H, int(y + r))
    A[:, 2] -= (x0, y0); fa, a = [cv2.GaussianBlur(cv2.warpAffine(k, A, (x1 - x0, y1 - y0), flags=1 if s > .7 else 3), (0, 0), weich) for k in (fa, a)]; o = im.copy(); R = im[y0:y1, x0:x1].astype('f4') / 255; o[y0:y1, x0:x1] = (np.clip(R * (1 - a[..., None]) + fa * li * a[..., None], 0, 1) * 255 + .5).astype('u1'); return o
